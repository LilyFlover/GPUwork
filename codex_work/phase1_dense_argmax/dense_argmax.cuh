#pragma once
#include <climits>
#include <math_constants.h>

// 16 lanes/sample, 16 samples/CTA. Ten lanes compute the ten ordered FP32 dots;
// invalid classes are -inf/INT_MAX. No lane returns before the shared barrier or
// shuffles, including partial CTAs. Ties always select the smaller class index.
template<bool STORE_LOGITS>
__global__ void phase1_dense_argmax(const float* __restrict__ x,
                                  const float* __restrict__ weights,
                                  const float* __restrict__ bias,
                                  int* __restrict__ prediction,
                                  float* __restrict__ debug_logits,int n) {
    __shared__ float w[10][65];
    for(int j=threadIdx.x;j<640;j+=blockDim.x)
        w[j/64][j%64]=weights[j];
    __syncthreads();
    const int lane=threadIdx.x&15;
    const int sample=blockIdx.x*16+threadIdx.x/16;
    float value=-CUDART_INF_F;
    int index=INT_MAX;
    if(sample<n && lane<10) {
        value=bias[lane]; index=lane;
        #pragma unroll
        for(int k=0;k<64;++k) value+=x[sample*64+k]*w[lane][k];
        if(STORE_LOGITS) debug_logits[sample*10+lane]=value;
    }
    #pragma unroll
    for(int delta=8;delta>0;delta/=2) {
        float other=__shfl_down_sync(0xffffffffu,value,delta,16);
        int other_index=__shfl_down_sync(0xffffffffu,index,delta,16);
        if(lane+delta<16 && (other>value || (other==value && other_index<index))) {
            value=other; index=other_index;
        }
    }
    if(sample<n && lane==0) prediction[sample]=index;
}

struct Phase1Net {
    // Keep exactly the same allocations as the frozen fused reference. Removing
    // unused buffers is a different experiment and is deliberately not combined.
    InferenceNet state;
    explicit Phase1Net(int capacity):state(capacity) {}
    void forward(int n,bool candidate,cudaStream_t stream) {
        auto& s=state;
        // One common host/GPU prefix for both variants, identical to frozen fused.
        fused_conv_pool<1,28,8,1,true><<<dim3(8,n),128,0,stream>>>(s.raw.p,s.w.p,s.w.p+200,s.p1.p); LAUNCH();
        fused_conv_pool<8,12,16,4,false><<<dim3(4,n),64,0,stream>>>(s.p1.p,s.w.p+208,s.w.p+3408,s.p2.p); LAUNCH();
        tiled_dense<256,64,true><<<dim3(4,(n+15)/16),dim3(16,16),0,stream>>>(s.p2.p,s.w.p+3424,s.w.p+19808,s.f1.p,n); LAUNCH();
        if(candidate) {
            phase1_dense_argmax<false><<<(n+15)/16,256,0,stream>>>(s.f1.p,s.w.p+19872,s.w.p+20512,s.pred.p,nullptr,n); LAUNCH();
        } else {
            tiled_dense<64,10,false><<<dim3(1,(n+15)/16),dim3(16,16),0,stream>>>(s.f1.p,s.w.p+19872,s.w.p+20512,s.z.p,n); LAUNCH();
            inference_argmax<<<blocks(n),T,0,stream>>>(s.z.p,s.pred.p,n); LAUNCH();
        }
    }
};
