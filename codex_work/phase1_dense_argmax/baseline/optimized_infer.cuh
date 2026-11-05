#pragma once
// FP32 inference candidates; same architecture/weight order as V0. No training state.
template<int CI, int H, int CO>
__global__ void fixed_conv(const float* __restrict__ x,const float* __restrict__ w,
                          const float* __restrict__ b,float* __restrict__ y,int n) {
    constexpr int S=H-4;
    int q=blockIdx.x*blockDim.x+threadIdx.x;
    if(q>=n*CO*S*S) return;
    int v=q%S,u=q/S%S,o=q/(S*S)%CO,a=q/(CO*S*S);
    float z=b[o];
    #pragma unroll
    for(int c=0;c<CI;++c) {
        #pragma unroll
        for(int r=0;r<5;++r) {
            #pragma unroll
            for(int t=0;t<5;++t)
                z+=x[((a*CI+c)*H+u+r)*H+v+t]*w[(o*CI+c)*25+r*5+t];
        }
    }
    y[q]=fmaxf(z,0.f);
}
template<int C,int H>
__global__ void inference_pool(const float* x,float* y,int n) {
    constexpr int S=H/2;
    int q=blockIdx.x*blockDim.x+threadIdx.x;
    if(q>=n*C*S*S) return;
    int base=q/(S*S)*H*H+2*(q/S%S)*H+2*(q%S);
    float z=x[base];
    z=fmaxf(z,x[base+1]); z=fmaxf(z,x[base+H]); z=fmaxf(z,x[base+H+1]);
    y[q]=z;
}
// Each block shares an input image and a small group of filters. A thread keeps
// four convolution accumulators; ReLU+2x2 pool never writes the unpooled tensor.
template<int CI,int H,int CO,int GROUP,bool NORMALIZE>
__global__ void fused_conv_pool(const float* __restrict__ x,const float* __restrict__ w,
                               const float* __restrict__ b,float* __restrict__ y) {
    constexpr int P=(H-4)/2;
    __shared__ float input[CI*H*H];
    __shared__ float filters[GROUP*CI*25];
    int a=blockIdx.y,first=blockIdx.x*GROUP;
    for(int j=threadIdx.x;j<CI*H*H;j+=blockDim.x) {
        float v=x[a*CI*H*H+j];
        input[j]=NORMALIZE?(v-.1307f)/.3081f:v;
    }
    for(int j=threadIdx.x;j<GROUP*CI*25;j+=blockDim.x)
        filters[j]=w[first*CI*25+j];
    __syncthreads();
    for(int q=threadIdx.x;q<GROUP*P*P;q+=blockDim.x) {
        int channel=q/(P*P),o=first+channel,u=q/P%P,v=q%P;
        float z0=b[o],z1=z0,z2=z0,z3=z0;
        #pragma unroll
        for(int c=0;c<CI;++c) {
            #pragma unroll
            for(int r=0;r<5;++r) {
                #pragma unroll
                for(int t=0;t<5;++t) {
                    int j=(c*H+2*u+r)*H+2*v+t;
                    float f=filters[(channel*CI+c)*25+r*5+t];
                    z0+=input[j]*f; z1+=input[j+1]*f;
                    z2+=input[j+H]*f; z3+=input[j+H+1]*f;
                }
            }
        }
        y[((a*CO+o)*P+u)*P+v]=fmaxf(0.f,fmaxf(fmaxf(z0,z1),fmaxf(z2,z3)));
    }
}
template<int IN,int OUT,bool RELU>
__global__ void tiled_dense(const float* __restrict__ x,const float* __restrict__ w,
                            const float* __restrict__ b,float* __restrict__ y,int n) {
    // Padding avoids shared-memory bank conflicts when reading filter columns.
    __shared__ float aa[16][17],bb[16][17];
    int tx=threadIdx.x,ty=threadIdx.y,a=blockIdx.y*16+ty,o=blockIdx.x*16+tx;
    float z=o<OUT?b[o]:0.f;
    #pragma unroll 1
    for(int base=0;base<IN;base+=16) {
        aa[ty][tx]=a<n && base+tx<IN?x[a*IN+base+tx]:0.f;
        int filter=blockIdx.x*16+ty;
        bb[ty][tx]=filter<OUT && base+tx<IN?w[filter*IN+base+tx]:0.f;
        __syncthreads();
        #pragma unroll
        for(int j=0;j<16;++j) z+=aa[ty][j]*bb[tx][j];
        __syncthreads();
    }
    if(a<n && o<OUT) y[a*OUT+o]=RELU?fmaxf(z,0.f):z;
}
__global__ void inference_argmax(const float* z,int* pred,int n) {
    int a=blockIdx.x*blockDim.x+threadIdx.x;
    if(a>=n) return;
    float mx=z[a*10]; int best=0;
    #pragma unroll
    for(int j=1;j<10;++j) if(z[a*10+j]>mx) { mx=z[a*10+j]; best=j; }
    pred[a]=best;
}
struct InferenceNet {
    Device<float> w,raw,x,c1,p1,c2,p2,f1,z;
    Device<int> pred;
    explicit InferenceNet(int b):w(20522),raw(b*784),x(b*784),c1(b*4608),p1(b*1152),
        c2(b*1024),p2(b*256),f1(b*64),z(b*10),pred(b) {}
    void forward(int n,const std::string& backend,cudaStream_t stream=0) {
        if(backend=="fused") {
            fused_conv_pool<1,28,8,1,true><<<dim3(8,n),128,0,stream>>>(raw.p,w.p,w.p+200,p1.p); LAUNCH();
            fused_conv_pool<8,12,16,4,false><<<dim3(4,n),64,0,stream>>>(p1.p,w.p+208,w.p+3408,p2.p); LAUNCH();
        } else {
            normalize<<<blocks(n*784),T,0,stream>>>(raw.p,x.p,n*784); LAUNCH();
            if(backend=="lean") {
                conv_f<<<blocks(n*4608),T,0,stream>>>(x.p,w.p,w.p+200,c1.p,n,1,28,8,5); LAUNCH();
            } else {
                fixed_conv<1,28,8><<<blocks(n*4608),T,0,stream>>>(x.p,w.p,w.p+200,c1.p,n); LAUNCH();
            }
            inference_pool<8,24><<<blocks(n*1152),T,0,stream>>>(c1.p,p1.p,n); LAUNCH();
            if(backend=="lean") {
                conv_f<<<blocks(n*1024),T,0,stream>>>(p1.p,w.p+208,w.p+3408,c2.p,n,8,12,16,5); LAUNCH();
            } else {
                fixed_conv<8,12,16><<<blocks(n*1024),T,0,stream>>>(p1.p,w.p+208,w.p+3408,c2.p,n); LAUNCH();
            }
            inference_pool<16,8><<<blocks(n*256),T,0,stream>>>(c2.p,p2.p,n); LAUNCH();
        }
        if(backend=="lean") {
            dense_f<<<blocks(n*64),T,0,stream>>>(p2.p,w.p+3424,w.p+19808,f1.p,n,256,64,true); LAUNCH();
            dense_f<<<blocks(n*10),T,0,stream>>>(f1.p,w.p+19872,w.p+20512,z.p,n,64,10,false); LAUNCH();
        } else {
            tiled_dense<256,64,true><<<dim3(4,(n+15)/16),dim3(16,16),0,stream>>>(p2.p,w.p+3424,w.p+19808,f1.p,n); LAUNCH();
            tiled_dense<64,10,false><<<dim3(1,(n+15)/16),dim3(16,16),0,stream>>>(f1.p,w.p+19872,w.p+20512,z.p,n); LAUNCH();
        }
        inference_argmax<<<blocks(n),T,0,stream>>>(z.p,pred.p,n); LAUNCH();
    }
};
template<class V> struct Pinned {
    V* p=nullptr;
    explicit Pinned(size_t n) { CUDA(cudaMallocHost(reinterpret_cast<void**>(&p),n*sizeof(V))); }
    ~Pinned() { if(p) cudaFreeHost(p); }
    Pinned(const Pinned&)=delete;
    Pinned& operator=(const Pinned&)=delete;
};
struct InferenceStream {
    cudaStream_t stream;
    InferenceStream() { CUDA(cudaStreamCreateWithFlags(&stream,cudaStreamNonBlocking)); }
    ~InferenceStream() { cudaStreamSynchronize(stream); cudaStreamDestroy(stream); }
};
