// Handwritten CUDA CNN. No external numerical libraries.
// NCHW float32 [0,1] input, int32 labels; little-endian model and data.
#include <cuda_runtime.h>
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include "inference_config.h"

namespace fs = std::filesystem;
#define CUDA(call) do { cudaError_t e=(call); if(e!=cudaSuccess) \
 throw std::runtime_error(std::string(#call)+": "+cudaGetErrorString(e)); } while(0)
#define LAUNCH() CUDA(cudaGetLastError())
constexpr int T=256;
int blocks(int n) { return (n+T-1)/T; }
void require(bool ok,const std::string& message) {
    if(!ok) throw std::runtime_error(message);
}
template<class V> struct Device {
    V* p=nullptr; size_t size;
    explicit Device(size_t n):size(n) { CUDA(cudaMalloc(reinterpret_cast<void**>(&p),n*sizeof(V))); }
    ~Device() { if(p) cudaFree(p); }
    Device(const Device&)=delete;
    Device& operator=(const Device&)=delete;
    void put(const std::vector<V>& v) {
        require(v.size()<=size,"device buffer overflow");
        CUDA(cudaMemcpy(p,v.data(),v.size()*sizeof(V),cudaMemcpyHostToDevice));
    }
    std::vector<V> get(size_t n) const {
        require(n<=size,"device read overflow");
        std::vector<V> v(n);
        CUDA(cudaMemcpy(v.data(),p,n*sizeof(V),cudaMemcpyDeviceToHost)); return v;
    }
};
__global__ void normalize(const float* x,float* y,int count) {
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i<count) y[i]=(x[i]-0.1307f)/0.3081f;
}
__global__ void conv_f(const float* x,const float* w,const float* b,float* y,
                       int n,int ci,int h,int co,int k) {
    int q=blockIdx.x*blockDim.x+threadIdx.x, s=h-k+1;
    if(q>=n*co*s*s) return;
    int v=q%s,u=q/s%s,o=q/(s*s)%co,a=q/(co*s*s);
    float z=b[o];
    for(int c=0;c<ci;++c) for(int r=0;r<k;++r) for(int t=0;t<k;++t)
        z+=x[((a*ci+c)*h+u+r)*h+v+t]*w[((o*ci+c)*k+r)*k+t];
    y[q]=fmaxf(z,0.f);
}
__global__ void relu_b(const float* y,float* dy,int count) {
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i<count && y[i]<=0) dy[i]=0;
}
__global__ void pool_f(const float* x,float* y,int* arg,int n,int c,int h) {
    int q=blockIdx.x*blockDim.x+threadIdx.x, s=h/2;
    if(q>=n*c*s*s) return;
    int v=q%s,u=q/s%s,a=q/(s*s);
    int base=a*h*h+2*u*h+2*v, best=base;
    float z=x[base];
    for(int r=0;r<2;++r) for(int t=0;t<2;++t) {
        int j=base+r*h+t; if(x[j]>z) { z=x[j]; best=j; }
    }
    y[q]=z; arg[q]=best;
}
__global__ void pool_b(const float* dy,const int* arg,float* dx,int count) {
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    // Windows never overlap (kernel=stride=2), hence no atomics or races.
    if(i<count) dx[arg[i]]=dy[i];
}
__global__ void dense_f(const float* x,const float* w,const float* b,float* y,
                        int n,int in,int out,bool relu) {
    int q=blockIdx.x*blockDim.x+threadIdx.x;
    if(q>=n*out) return;
    int a=q/out,o=q%out; float z=b[o];
    for(int j=0;j<in;++j) z+=x[a*in+j]*w[o*in+j];
    y[q]=relu?fmaxf(z,0.f):z;
}
__global__ void dense_dx(const float* dy,const float* w,float* dx,int n,int in,int out) {
    int q=blockIdx.x*blockDim.x+threadIdx.x;
    if(q>=n*in) return;
    int a=q/in,j=q%in; float z=0;
    for(int o=0;o<out;++o) z+=dy[a*out+o]*w[o*in+j];
    dx[q]=z;
}
__global__ void dense_dw(const float* x,const float* dy,float* dw,float* db,
                         int n,int in,int out) {
    int q=blockIdx.x*blockDim.x+threadIdx.x;
    if(q<in*out) {
        int o=q/in,j=q%in; float z=0;
        for(int a=0;a<n;++a) z+=x[a*in+j]*dy[a*out+o];
        dw[q]=z;
    }
    if(q<out) {
        float z=0; for(int a=0;a<n;++a) z+=dy[a*out+q]; db[q]=z;
    }
}
__global__ void conv_dw(const float* x,const float* dy,float* dw,float* db,
                        int n,int ci,int h,int co,int k) {
    __shared__ float buf[T];
    int q=blockIdx.x,tid=threadIdx.x,s=h-k+1, wc=co*ci*k*k;
    bool bias=q>=wc; int o=bias?q-wc:q/(ci*k*k);
    int t=q%k,r=q/k%k,c=q/(k*k)%ci;
    float z=0;
    for(int j=tid;j<n*s*s;j+=T) {
        int v=j%s,u=j/s%s,a=j/(s*s);
        float d=dy[((a*co+o)*s+u)*s+v];
        z+=bias?d:d*x[((a*ci+c)*h+u+r)*h+v+t];
    }
    buf[tid]=z; __syncthreads();
    for(int step=T/2;step;step/=2) {
        if(tid<step) buf[tid]+=buf[tid+step]; __syncthreads();
    }
    if(tid==0) { if(bias) db[o]=buf[0]; else dw[q]=buf[0]; }
}
__global__ void conv_dx(const float* dy,const float* w,float* dx,
                        int n,int ci,int h,int co,int k) {
    int q=blockIdx.x*blockDim.x+threadIdx.x,s=h-k+1;
    if(q>=n*ci*h*h) return;
    int v=q%h,u=q/h%h,c=q/(h*h)%ci,a=q/(ci*h*h);
    float z=0;
    for(int o=0;o<co;++o) for(int r=0;r<k;++r) for(int t=0;t<k;++t) {
        int i=u-r,j=v-t;
        if(i>=0 && i<s && j>=0 && j<s)
            z+=dy[((a*co+o)*s+i)*s+j]*w[((o*ci+c)*k+r)*k+t];
    }
    dx[q]=z;
}
__global__ void softmax_loss(const float* logits,const int* labels,float* grad,
                             float* losses,int* predictions,int n) {
    int a=blockIdx.x*blockDim.x+threadIdx.x;
    if(a>=n) return;
    float mx=logits[a*10],sum=0; int best=0;
    for(int j=1;j<10;++j) if(logits[a*10+j]>mx) { mx=logits[a*10+j]; best=j; }
    for(int j=0;j<10;++j) sum+=expf(logits[a*10+j]-mx);
    predictions[a]=best;
    if(labels) {
        losses[a]=(mx-logits[a*10+labels[a]])+logf(sum);
        for(int j=0;j<10;++j)
            grad[a*10+j]=(expf(logits[a*10+j]-mx)/sum-(j==labels[a]))/n;
    }
}
__global__ void adam(float* w,const float* g,float* m,float* v,int count,
                      float lr,float c1,float c2) {
    int i=blockIdx.x*blockDim.x+threadIdx.x;
    if(i>=count) return;
    float a=m[i]=0.9f*m[i]+0.1f*g[i], b=v[i]=0.999f*v[i]+0.001f*g[i]*g[i];
    w[i]-=lr*(a/c1)/(sqrtf(b/c2)+1e-8f);
}
struct Param {
    Device<float> w,g,m,v; int count;
    Param(int n,int fan,std::mt19937& rng,bool bias=false):w(n),g(n),m(n),v(n),count(n) {
        std::vector<float> host(n,0);
        if(!bias) {
            std::normal_distribution<float> d(0,std::sqrt(2.f/fan));
            for(float& x:host) x=d(rng);
        }
        w.put(host); CUDA(cudaMemset(m.p,0,n*sizeof(float))); CUDA(cudaMemset(v.p,0,n*sizeof(float)));
    }
};
struct Net {
    int cap,step=0;
    std::mt19937 rng;
    Param cw1,cb1,cw2,cb2,fw1,fb1,fw2,fb2;
    std::array<Param*,8> params;
    Device<float> raw,x,c1,p1,c2,p2,f1,z,dc1,dp1,dc2,dp2,df1,dz,loss;
    Device<int> a1,a2,labels,pred;
    explicit Net(int b,uint32_t seed=42):cap(b),rng(seed),
        cw1(8*25,25,rng),cb1(8,1,rng,true),cw2(16*8*25,8*25,rng),cb2(16,1,rng,true),
        fw1(64*256,256,rng),fb1(64,1,rng,true),fw2(10*64,64,rng),fb2(10,1,rng,true),
        params{&cw1,&cb1,&cw2,&cb2,&fw1,&fb1,&fw2,&fb2},
        raw(b*784),x(b*784),c1(b*8*24*24),p1(b*8*12*12),
        c2(b*16*8*8),p2(b*256),f1(b*64),z(b*10),
        dc1(b*8*24*24),dp1(b*8*12*12),dc2(b*16*8*8),dp2(b*256),
        df1(b*64),dz(b*10),loss(b),a1(b*8*12*12),a2(b*256),labels(b),pred(b) {}
    void forward(int n) {
        require(n>0 && n<=cap,"invalid network batch");
        normalize<<<blocks(n*784),T>>>(raw.p,x.p,n*784); LAUNCH();
        conv_f<<<blocks(n*8*24*24),T>>>(x.p,cw1.w.p,cb1.w.p,c1.p,n,1,28,8,5); LAUNCH();
        pool_f<<<blocks(n*8*12*12),T>>>(c1.p,p1.p,a1.p,n,8,24); LAUNCH();
        conv_f<<<blocks(n*16*8*8),T>>>(p1.p,cw2.w.p,cb2.w.p,c2.p,n,8,12,16,5); LAUNCH();
        pool_f<<<blocks(n*256),T>>>(c2.p,p2.p,a2.p,n,16,8); LAUNCH();
        dense_f<<<blocks(n*64),T>>>(p2.p,fw1.w.p,fb1.w.p,f1.p,n,256,64,true); LAUNCH();
        dense_f<<<blocks(n*10),T>>>(f1.p,fw2.w.p,fb2.w.p,z.p,n,64,10,false); LAUNCH();
    }
    void objective(int n,bool training) {
        softmax_loss<<<blocks(n),T>>>(z.p,training?labels.p:nullptr,dz.p,loss.p,pred.p,n); LAUNCH();
    }
    void backward(int n) {
        dense_dw<<<blocks(640),T>>>(f1.p,dz.p,fw2.g.p,fb2.g.p,n,64,10); LAUNCH();
        dense_dx<<<blocks(n*64),T>>>(dz.p,fw2.w.p,df1.p,n,64,10); LAUNCH();
        relu_b<<<blocks(n*64),T>>>(f1.p,df1.p,n*64); LAUNCH();
        dense_dw<<<blocks(64*256),T>>>(p2.p,df1.p,fw1.g.p,fb1.g.p,n,256,64); LAUNCH();
        dense_dx<<<blocks(n*256),T>>>(df1.p,fw1.w.p,dp2.p,n,256,64); LAUNCH();
        CUDA(cudaMemset(dc2.p,0,n*16*8*8*sizeof(float)));
        pool_b<<<blocks(n*256),T>>>(dp2.p,a2.p,dc2.p,n*256); LAUNCH();
        relu_b<<<blocks(n*16*8*8),T>>>(c2.p,dc2.p,n*16*8*8); LAUNCH();
        conv_dw<<<16*8*25+16,T>>>(p1.p,dc2.p,cw2.g.p,cb2.g.p,n,8,12,16,5); LAUNCH();
        conv_dx<<<blocks(n*8*12*12),T>>>(dc2.p,cw2.w.p,dp1.p,n,8,12,16,5); LAUNCH();
        CUDA(cudaMemset(dc1.p,0,n*8*24*24*sizeof(float)));
        pool_b<<<blocks(n*8*12*12),T>>>(dp1.p,a1.p,dc1.p,n*8*12*12); LAUNCH();
        relu_b<<<blocks(n*8*24*24),T>>>(c1.p,dc1.p,n*8*24*24); LAUNCH();
        conv_dw<<<8*25+8,T>>>(x.p,dc1.p,cw1.g.p,cb1.g.p,n,1,28,8,5); LAUNCH();
    }
    void update(float lr) {
        ++step; float c1=1-std::pow(0.9f,step),c2=1-std::pow(0.999f,step);
        for(auto p:params) {
            adam<<<blocks(p->count),T>>>(p->w.p,p->g.p,p->m.p,p->v.p,p->count,lr,c1,c2); LAUNCH();
        }
    }
};
uint32_t checksum(const std::vector<float>& v) {
    uint32_t h=2166136261u;
    for(size_t i=0;i<v.size()*sizeof(float);++i) {
        h^=reinterpret_cast<const unsigned char*>(v.data())[i]; h*=16777619u;
    }
    return h;
}
std::vector<float> weights(Net& net) {
    std::vector<float> v;
    for(auto p:net.params) { auto a=p->w.get(p->count); v.insert(v.end(),a.begin(),a.end()); }
    return v;
}
void assign(Net& net,const std::vector<float>& w) {
    size_t offset=0;
    for(auto p:net.params) {
        require(offset+p->count<=w.size(),"invalid model length");
        p->w.put(std::vector<float>(w.begin()+offset,w.begin()+offset+p->count)); offset+=p->count;
    }
    require(offset==w.size(),"model contains excess parameters");
}
void save(Net& net,const fs::path& dir) {
    fs::create_directories(dir); auto w=weights(net);
    for(float x:w) require(std::isfinite(x),"nonfinite weights; refusing to save");
    std::ofstream f(dir/"model.bin.tmp",std::ios::binary|std::ios::trunc);
    require(bool(f),"cannot create model");
    const char magic[8]={'M','N','C','U','D','A','0','1'};
    uint32_t header[3]={1,static_cast<uint32_t>(w.size()),checksum(w)};
    f.write(magic,8); f.write(reinterpret_cast<char*>(header),sizeof(header));
    f.write(reinterpret_cast<char*>(w.data()),w.size()*sizeof(float)); f.close();
    require(bool(f),"model write failed"); fs::rename(dir/"model.bin.tmp",dir/"model.bin");
}
std::vector<float> read_model(const fs::path& dir) {
    std::ifstream f(dir/"model.bin",std::ios::binary);
    require(bool(f),"cannot open model.bin in "+dir.string());
    char magic[8]; uint32_t h[3]={};
    f.read(magic,8); f.read(reinterpret_cast<char*>(h),sizeof(h));
    constexpr size_t count=20522;
    require(bool(f) && std::memcmp(magic,"MNCUDA01",8)==0 && h[0]==1 && h[1]==count,"model format/architecture mismatch");
    std::vector<float> w(count); f.read(reinterpret_cast<char*>(w.data()),count*sizeof(float));
    require(bool(f) && f.peek()==EOF,"truncated model or trailing bytes");
    require(checksum(w)==h[2],"model checksum mismatch");
    for(float x:w) require(std::isfinite(x),"nonfinite model parameter");
    return w;
}
void load(Net& net,const fs::path& dir) {
    assign(net,read_model(dir));
}
template<class V> std::vector<V> read_binary(const fs::path& p,size_t count) {
    require(fs::file_size(p)==count*sizeof(V),"wrong file size: "+p.string());
    std::vector<V> a(count); std::ifstream f(p,std::ios::binary);
    f.read(reinterpret_cast<char*>(a.data()),a.size()*sizeof(V));
    require(bool(f),"failed reading "+p.string()); return a;
}
int integer(const char* s,int lo,int hi,const std::string& name) {
    std::string v(s); size_t pos=0; long long n=std::stoll(v,&pos);
    require(pos==v.size() && n>=lo && n<=hi,"invalid "+name); return static_cast<int>(n);
}
int env_int(const char* name,int fallback,int lo,int hi) {
    const char* v=std::getenv(name); return v?integer(v,lo,hi,name):fallback;
}
float env_lr() {
    const char* v=std::getenv("CNN_LR"); if(!v) return 0.001f;
    size_t pos; float f=std::stof(v,&pos);
    require(pos==std::strlen(v) && std::isfinite(f) && f>0 && f<=1,"invalid CNN_LR"); return f;
}
void check_images(const std::vector<float>& x) {
    // Construct the diagnostic only on failure, rather than once per pixel.
    for(float v:x) if(!std::isfinite(v) || v<0 || v>1)
        throw std::runtime_error("images must be finite float32 in [0,1]; prepare with scripts/prepare_mnist.py");
}
void check_platform() {
    uint32_t one=1; require(*reinterpret_cast<unsigned char*>(&one)==1 && sizeof(float)==4 && sizeof(int)==4,"requires little-endian float32/int32 host");
    int count=0; CUDA(cudaGetDeviceCount(&count)); require(count>0,"no CUDA GPU available");
}
struct Events {
    cudaEvent_t begin,end;
    Events() { CUDA(cudaEventCreate(&begin)); CUDA(cudaEventCreate(&end)); }
    ~Events() { cudaEventDestroy(begin); cudaEventDestroy(end); }
};
#include "optimized_infer.cuh"
std::string inference_device() {
    cudaDeviceProp prop{}; CUDA(cudaGetDeviceProperties(&prop,0)); return prop.name;
}
void train_app(char** argv,int n) {
    auto images=read_binary<float>(argv[1],size_t(n)*784); check_images(images);
    auto labels=read_binary<int>(argv[2],n);
    for(int k:labels) require(k>=0 && k<10,"label outside [0,9]");
    int batch=env_int("CNN_BATCH",128,1,4096),epochs=env_int("CNN_EPOCHS",20,1,1000);
    int seed=env_int("CNN_SEED",42,0,2147483647); float lr=env_lr();
    fs::path dir=argv[8]; fs::create_directories(dir);
    Net net(batch,seed); std::mt19937 rng(seed);
    std::vector<int> order(n); std::iota(order.begin(),order.end(),0);
    std::ofstream log(dir/"training.csv"); require(bool(log),"cannot create training.csv");
    log<<"epoch,loss,accuracy,learning_rate,seconds\n";
    for(int e=1;e<=epochs;++e) {
        auto start=std::chrono::steady_clock::now();
        std::shuffle(order.begin(),order.end(),rng); double total=0; int correct=0;
        float rate=lr*(e>15?0.25f:e>10?0.5f:1.f);
        for(int base=0;base<n;base+=batch) {
            int b=std::min(batch,n-base); std::vector<float> x(size_t(b)*784); std::vector<int> y(b);
            for(int j=0;j<b;++j) {
                std::copy_n(images.data()+size_t(order[base+j])*784,784,x.data()+j*784);
                y[j]=labels[order[base+j]];
            }
            net.raw.put(x); net.labels.put(y); net.forward(b); net.objective(b,true); net.backward(b);
            auto losses=net.loss.get(b); auto p=net.pred.get(b);
            for(int j=0;j<b;++j) { require(std::isfinite(losses[j]),"nonfinite loss"); total+=losses[j]; correct+=p[j]==y[j]; }
            net.update(rate);
        }
        CUDA(cudaDeviceSynchronize()); save(net,dir);
        double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        log<<e<<","<<std::setprecision(10)<<total/n<<","<<double(correct)/n<<","<<rate<<","<<sec<<"\n"; log.flush();
        std::cerr<<"epoch="<<e<<" loss="<<total/n<<" train_accuracy="<<double(correct)/n
                 <<" lr="<<rate<<" seconds="<<sec<<"\n";
    }
    std::ofstream meta(dir/"training_config.json");
    meta<<"{\"epochs\":"<<epochs<<",\"batch\":"<<batch<<",\"seed\":"<<seed<<",\"lr\":"<<lr<<",\"samples\":"<<n<<"}\n";
}
void infer_app_v0(char** argv,int n) {
    const char* dir=std::getenv("COURSE_MODEL_DIR"); require(dir && *dir,"COURSE_MODEL_DIR is required");
    auto input=read_binary<float>(argv[1],size_t(n)*784); check_images(input);
    int batch=std::min(n,env_int("CNN_INFER_BATCH",CNN_DEFAULT_INFER_BATCH,1,10000));
    Net net(batch); load(net,dir);
    // Fixed sample count across batch configurations; independent of batch size.
    int warm=std::min(512,n);
    for(int base=0;base<warm;base+=batch) {
        int b=std::min(batch,warm-base);
        CUDA(cudaMemcpy(net.raw.p,input.data()+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice));
        net.forward(b); net.objective(b,false);
    }
    CUDA(cudaDeviceSynchronize());
    Events timer; std::vector<int> result(n);
    CUDA(cudaEventRecord(timer.begin));
    for(int base=0;base<n;base+=batch) {
        int b=std::min(batch,n-base);
        CUDA(cudaMemcpy(net.raw.p,input.data()+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice));
        net.forward(b); net.objective(b,false);
        CUDA(cudaMemcpy(result.data()+base,net.pred.p,b*sizeof(int),cudaMemcpyDeviceToHost));
    }
    CUDA(cudaEventRecord(timer.end)); CUDA(cudaEventSynchronize(timer.end));
    float ms; CUDA(cudaEventElapsedTime(&ms,timer.begin,timer.end));
    std::cerr<<std::setprecision(9)<<"{\"samples\":"<<n<<",\"batch\":"<<batch
             <<",\"backend\":\"v0\",\"device_name\":\""<<inference_device()<<"\",\"warmup_samples\":"<<warm
             <<",\"h2d_forward_d2h_ms\":"<<ms<<"}\n";
    std::ostringstream out; for(int p:result) out<<p<<"\n"; std::cout<<out.str();
    require(bool(std::cout),"prediction stdout write failed");
}
void infer_app(char** argv,int n) {
    const char* setting=std::getenv("CNN_BACKEND");
    std::string backend=setting?setting:CNN_DEFAULT_BACKEND;
    require(backend=="v0" || backend=="lean" || backend=="specialized" || backend=="fused","invalid CNN_BACKEND");
    if(backend=="v0") { infer_app_v0(argv,n); return; }
    const char* dir=std::getenv("COURSE_MODEL_DIR"); require(dir && *dir,"COURSE_MODEL_DIR is required");
    auto input=read_binary<float>(argv[1],size_t(n)*784); check_images(input);
    int batch=std::min(n,env_int("CNN_INFER_BATCH",CNN_DEFAULT_INFER_BATCH,1,10000));
    InferenceNet net(batch); net.w.put(read_model(dir));
    Pinned<float> host_input(input.size()); Pinned<int> result(n);
    std::copy(input.begin(),input.end(),host_input.p);
    InferenceStream queue; auto stream=queue.stream;
    int warm=std::min(512,n);
    for(int base=0;base<warm;base+=batch) {
        int b=std::min(batch,warm-base);
        CUDA(cudaMemcpyAsync(net.raw.p,host_input.p+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice,stream));
        net.forward(b,backend,stream);
    }
    CUDA(cudaStreamSynchronize(stream));
    Events timer;
    CUDA(cudaEventRecord(timer.begin,stream));
    for(int base=0;base<n;base+=batch) {
        int b=std::min(batch,n-base);
        CUDA(cudaMemcpyAsync(net.raw.p,host_input.p+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice,stream));
        net.forward(b,backend,stream);
        CUDA(cudaMemcpyAsync(result.p+base,net.pred.p,b*sizeof(int),cudaMemcpyDeviceToHost,stream));
    }
    CUDA(cudaEventRecord(timer.end,stream)); CUDA(cudaEventSynchronize(timer.end));
    float ms; CUDA(cudaEventElapsedTime(&ms,timer.begin,timer.end));
    std::cerr<<std::setprecision(9)<<"{\"samples\":"<<n<<",\"batch\":"<<batch
             <<",\"backend\":\""<<backend<<"\",\"device_name\":\""<<inference_device()<<"\",\"warmup_samples\":"<<warm
             <<",\"h2d_forward_d2h_ms\":"<<ms<<"}\n";
    std::ostringstream out; for(int i=0;i<n;++i) out<<result.p[i]<<"\n"; std::cout<<out.str();
    require(bool(std::cout),"prediction stdout write failed");
}
#ifdef APP_TEST
void self_test(); // defined in tests/cuda_checks.h below
#include "tests/cuda_checks.h"
#endif
int main(int argc,char** argv) {
    try {
        check_platform();
#ifdef APP_TRAIN
        require(argc==9,"usage: train images.f32 labels.i32 N C H W K work_dir");
        int n=integer(argv[3],1,1000000,"N");
        require(integer(argv[4],1,1,"C")==1 && integer(argv[5],28,28,"H")==28 &&
                integer(argv[6],28,28,"W")==28 && integer(argv[7],10,10,"K")==10,"MNIST shape required");
        train_app(argv,n);
#elif defined(APP_INFER)
        require(argc==7,"usage: infer images.f32 N C H W K");
        int n=integer(argv[2],1,1000000,"N");
        require(integer(argv[3],1,1,"C")==1 && integer(argv[4],28,28,"H")==28 &&
                integer(argv[5],28,28,"W")==28 && integer(argv[6],10,10,"K")==10,"MNIST shape required");
        infer_app(argv,n);
#else
        self_test();
#endif
        return 0;
    } catch(const std::exception& e) { std::cerr<<"error: "<<e.what()<<"\n"; return 1; }
}
