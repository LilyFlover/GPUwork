#pragma once
// GPU correctness tests only. Timing values produced here are not benchmarks.
void phase1_compare(const std::vector<float>& a,const std::vector<float>& b) {
    require(a.size()==b.size(),"logit size mismatch");
    for(size_t i=0;i<a.size();++i)
        require(std::isfinite(a[i]) && std::isfinite(b[i]) && std::abs(a[i]-b[i])<=2e-5f*(1+std::abs(a[i])),"dense logits mismatch");
}
void phase1_head_tests() {
    std::mt19937 rng(934); std::uniform_real_distribution<float> d(-.5f,.5f);
    for(int n:{1,2,3,15,16,17,31,32,129,784,1024,1031}) {
        Device<float> x(n*64),w(640),b(10),ref_z(n*10),test_z(n*10+16);
        Device<int> ref_p(n),test_p(n+16);
        std::vector<float> hx(n*64),hw(640),hb(10);
        for(float& a:hx) a=d(rng); for(float& a:hw) a=d(rng); for(float& a:hb) a=d(rng);
        x.put(hx);
        for(int scenario=0;scenario<5;++scenario) {
            if(scenario>0) {
                std::fill(hw.begin(),hw.end(),0.f); std::fill(hb.begin(),hb.end(),0.f);
                if(scenario==2) { hb[3]=1; hb[9]=1; }
                if(scenario==3) { hb[3]=1; hb[8]=std::nextafter(1.f,2.f); }
                if(scenario==4) { std::fill(hb.begin(),hb.end(),-2.f); hb[9]=-1; }
            }
            w.put(hw); b.put(hb); test_p.put(std::vector<int>(n+16,123456789));
            test_z.put(std::vector<float>(n*10+16,-7777.f));
            tiled_dense<64,10,false><<<dim3(1,(n+15)/16),dim3(16,16)>>>(x.p,w.p,b.p,ref_z.p,n); LAUNCH();
            inference_argmax<<<blocks(n),T>>>(ref_z.p,ref_p.p,n); LAUNCH();
            phase1_dense_argmax<true><<<(n+15)/16,256>>>(x.p,w.p,b.p,test_p.p,test_z.p,n); LAUNCH();
            auto z=test_z.get(n*10+16); auto predictions=test_p.get(n+16);
            phase1_compare(ref_z.get(n*10),std::vector<float>(z.begin(),z.begin()+n*10));
            require(std::vector<int>(predictions.begin(),predictions.begin()+n)==ref_p.get(n),"dense argmax mismatch");
            for(int j=n;j<n+16;++j) require(predictions[j]==123456789,"prediction guard overwritten");
            for(int j=n*10;j<n*10+16;++j) require(z[j]==-7777.f,"logit guard overwritten");
            if(scenario>0) {
                int wanted=scenario==1?0:scenario==2?3:scenario==3?8:9;
                for(int j=0;j<n;++j) require(predictions[j]==wanted,"tie-break/near-tie failed");
            }
            // Production specialization must agree without writing debug logits.
            phase1_dense_argmax<false><<<(n+15)/16,256>>>(x.p,w.p,b.p,test_p.p,nullptr,n); LAUNCH();
            auto production=test_p.get(n);
            require(production==ref_p.get(n),"production dense argmax mismatch");
        }
    }
}
void phase1_tests(const char* model_dir) {
    phase1_head_tests();
    Net initialized(1,123);
    auto parameters=model_dir?read_model(model_dir):weights(initialized);
    std::mt19937 rng(47); std::uniform_real_distribution<float> d(0,1);
    for(int n:{1,3,17,129,784,1024}) {
        std::vector<float> input(n*784); for(float& a:input) a=d(rng);
        std::fill_n(input.begin(),784,0.f);
        if(n>1) std::fill_n(input.begin()+784,784,1.f);
        Phase1Net ref(n),candidate(n); InferenceNet original(n);
        ref.state.w.put(parameters); candidate.state.w.put(parameters);
        ref.state.raw.put(input); candidate.state.raw.put(input);
        original.w.put(parameters); original.raw.put(input); original.forward(n,"fused");
        ref.forward(n,false,0); candidate.forward(n,true,0);
        CUDA(cudaDeviceSynchronize());
        phase1_compare(ref.state.f1.get(n*64),candidate.state.f1.get(n*64));
        phase1_compare(original.f1.get(n*64),ref.state.f1.get(n*64));
        require(original.pred.get(n)==ref.state.pred.get(n),"independent reference differs from frozen fused");
        require(ref.state.pred.get(n)==candidate.state.pred.get(n),"full-network prediction mismatch");
    }
    // Exercise real asynchronous reuse and a non-multiple final batch.
    std::vector<float> input(273*784); for(float& a:input) a=d(rng);
    auto reference=phase1_pipeline(input,parameters,273,128,false);
    auto candidate=phase1_pipeline(input,parameters,273,128,true);
    require(reference.predictions==candidate.predictions,"stream/tail batch mismatch");
    CUDA(cudaDeviceSynchronize());
    std::cerr<<"Phase 1 head, ties, tails, production path and full-network checks passed"<<(model_dir?" (provided model)":" (synthetic weights)")<<"\n";
}
