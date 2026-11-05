// CPU reference and GPU numerical tests; invoked by CTest on a CUDA machine.
std::vector<float> cpu_conv(const std::vector<float>& x,const std::vector<float>& w,
    const std::vector<float>& b,int n,int ci,int h,int co) {
    int s=h-4; std::vector<float> y(n*co*s*s);
    for(int a=0;a<n;++a) for(int o=0;o<co;++o) for(int u=0;u<s;++u) for(int v=0;v<s;++v) {
        float z=b[o];
        for(int c=0;c<ci;++c) for(int r=0;r<5;++r) for(int t=0;t<5;++t)
            z+=x[((a*ci+c)*h+u+r)*h+v+t]*w[((o*ci+c)*5+r)*5+t];
        y[((a*co+o)*s+u)*s+v]=std::max(0.f,z);
    } return y;
}
std::vector<float> cpu_pool(const std::vector<float>& x,int n,int c,int h) {
    int s=h/2; std::vector<float> y(n*c*s*s);
    for(int a=0;a<n*c;++a) for(int u=0;u<s;++u) for(int v=0;v<s;++v) {
        float z=-std::numeric_limits<float>::infinity();
        for(int r=0;r<2;++r) for(int t=0;t<2;++t) z=std::max(z,x[a*h*h+(2*u+r)*h+2*v+t]);
        y[a*s*s+u*s+v]=z;
    } return y;
}
std::vector<float> cpu_dense(const std::vector<float>& x,const std::vector<float>& w,
    const std::vector<float>& b,int n,int in,int out,bool relu) {
    std::vector<float> y(n*out);
    for(int a=0;a<n;++a) for(int o=0;o<out;++o) {
        float z=b[o]; for(int j=0;j<in;++j) z+=x[a*in+j]*w[o*in+j];
        y[a*out+o]=relu?std::max(0.f,z):z;
    } return y;
}
void close_arrays(const std::vector<float>& a,const std::vector<float>& b,const char* name) {
    require(a.size()==b.size(),"reference size mismatch");
    double worst=0;
    for(size_t i=0;i<a.size();++i) {
        double err=std::abs(a[i]-b[i])/(1+std::abs(b[i]));
        require(std::isfinite(err) && err<2e-4,std::string("CPU/GPU mismatch: ")+name);
        worst=std::max(worst,err);
    }
    std::cerr<<name<<" worst_scaled_error="<<worst<<"\n";
}
double test_loss(Net& net,int n) {
    net.forward(n); net.objective(n,true);
    auto v=net.loss.get(n); return std::accumulate(v.begin(),v.end(),0.0)/n;
}
void inference_checks() {
    for(int n:{1,3,17,129}) {
        Net ref(n,123); std::mt19937 rng(17); std::uniform_real_distribution<float> d(0,1);
        std::vector<float> input(n*784); for(float& x:input) x=d(rng);
        // Include constant inputs and ReLU/max-pool ties as well as random images.
        std::fill_n(input.begin(),784,0.f);
        if(n>1) std::fill_n(input.begin()+784,784,1.f);
        ref.raw.put(input); ref.forward(n); ref.objective(n,false);
        auto expected=ref.z.get(n*10); auto preds=ref.pred.get(n);
        InferenceNet fast(n); fast.w.put(weights(ref)); fast.raw.put(input);
        for(const char* backend:{"lean","specialized","fused"}) {
            fast.forward(n,backend); CUDA(cudaDeviceSynchronize());
            close_arrays(fast.p1.get(n*1152),ref.p1.get(n*1152),backend);
            close_arrays(fast.p2.get(n*256),ref.p2.get(n*256),backend);
            close_arrays(fast.z.get(n*10),expected,backend);
            require(fast.pred.get(n)==preds,"candidate predictions differ from reference");
        }
    }
    std::cerr<<"inference candidate checks passed for N=1,3,17,129\n";
}
void self_test() {
    inference_checks();
    constexpr int n=3; Net net(n,123);
    std::mt19937 random(4); std::uniform_real_distribution<float> d(0,1);
    std::vector<float> input(n*784); for(float& x:input) x=d(random);
    std::vector<int> labels={2,5,8}; net.raw.put(input); net.labels.put(labels); net.forward(n);
    auto x=input; for(float& v:x) v=(v-.1307f)/.3081f;
    close_arrays(net.x.get(n*784),x,"normalize");
    auto c1=cpu_conv(x,net.cw1.w.get(200),net.cb1.w.get(8),n,1,28,8);
    close_arrays(net.c1.get(c1.size()),c1,"conv1+relu");
    auto p1=cpu_pool(c1,n,8,24); close_arrays(net.p1.get(p1.size()),p1,"pool1");
    auto c2=cpu_conv(p1,net.cw2.w.get(3200),net.cb2.w.get(16),n,8,12,16);
    close_arrays(net.c2.get(c2.size()),c2,"conv2+relu");
    auto p2=cpu_pool(c2,n,16,8); close_arrays(net.p2.get(p2.size()),p2,"pool2");
    auto f1=cpu_dense(p2,net.fw1.w.get(16384),net.fb1.w.get(64),n,256,64,true);
    close_arrays(net.f1.get(f1.size()),f1,"dense1+relu");
    auto z=cpu_dense(f1,net.fw2.w.get(640),net.fb2.w.get(10),n,64,10,false);
    close_arrays(net.z.get(z.size()),z,"logits");
    net.objective(n,true); auto gpu_losses=net.loss.get(n);
    for(int a=0;a<n;++a) {
        double mx=*std::max_element(z.begin()+a*10,z.begin()+(a+1)*10),sum=0;
        for(int j=0;j<10;++j) sum+=std::exp(double(z[a*10+j])-mx);
        require(std::abs(gpu_losses[a]-(mx-z[a*10+labels[a]]+std::log(sum)))<1e-4,"cross entropy mismatch");
    }
    net.backward(n);
    // Central differences at the largest nonzero gradient per tensor.
    // ReLU/max-pool are piecewise smooth; two epsilons reduce kink sensitivity.
    for(auto p:net.params) {
        auto g=p->g.get(p->count),w=p->w.get(p->count);
        for(float a:g) require(std::isfinite(a),"nonfinite gradient");
        int i=std::max_element(g.begin(),g.end(),[](float a,float b){return std::abs(a)<std::abs(b);})-g.begin();
        require(std::abs(g[i])>1e-7,"unexpected all-zero tensor gradient");
        double best=1e9,num=0;
        for(float eps:{1e-3f,2e-4f}) {
            float orig=w[i]; w[i]=orig+eps; p->w.put(w); double hi=test_loss(net,n);
            w[i]=orig-eps; p->w.put(w); double lo=test_loss(net,n);
            w[i]=orig; p->w.put(w); double v=(hi-lo)/(2*eps);
            double error=std::abs(v-g[i])/(.01+std::abs(v)+std::abs(g[i]));
            if(error<best) { best=error; num=v; }
        }
        std::cerr<<"gradient tensor_size="<<p->count<<" analytic="<<g[i]<<" numerical="<<num<<" scaled_error="<<best<<"\n";
        require(best<.04,"finite difference gradient check failed");
    }
    // Force extreme logits to verify stable cross entropy (no exp overflow).
    std::vector<float> extreme(n*10,-1000); for(int a=0;a<n;++a) extreme[a*10+a]=1000;
    net.z.put(extreme); net.objective(n,true);
    for(float a:net.loss.get(n)) require(std::isfinite(a),"unstable softmax");
    auto dir=fs::temp_directory_path()/("mnist-cuda-test-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    try {
        net.forward(n); auto before=net.z.get(n*10); save(net,dir);
        Net other(n,9); load(other,dir); other.raw.put(input); other.forward(n);
        require(before==other.z.get(n*10),"model round trip changed logits");
        // Same sample must have identical logits alone and in a batch.
        Net single(1); load(single,dir); single.raw.put(std::vector<float>(input.begin(),input.begin()+784)); single.forward(1);
        close_arrays(single.z.get(10),std::vector<float>(before.begin(),before.begin()+10),"batch partition");
        // Actual Adam training must lower loss on a fixed small batch.
        double initial=test_loss(net,n);
        for(int j=0;j<60;++j) { net.forward(n); net.objective(n,true); net.backward(n); net.update(.001f); }
        double final=test_loss(net,n);
        std::cerr<<"tiny overfit initial="<<initial<<" final="<<final<<"\n";
        require(std::isfinite(final) && final<initial*.25,"tiny training did not reduce loss");
        fs::remove_all(dir);
    } catch(...) { fs::remove_all(dir); throw; }
    CUDA(cudaDeviceSynchronize());
    std::cerr<<"all CUDA numerical tests passed\n";
}
