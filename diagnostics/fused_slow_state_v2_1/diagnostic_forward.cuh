#pragma once
// Host launch sequence only. Kernels and weight layout come from frozen sources.
inline void diagnostic_forward(InferenceNet& net, int n, cudaStream_t stream,
                               StageEvents& stages, int batch_index) {
    auto& raw=net.raw; auto& w=net.w; auto& p1=net.p1; auto& p2=net.p2;
    auto& f1=net.f1; auto& z=net.z; auto& pred=net.pred;
    fused_conv_pool<1,28,8,1,true><<<dim3(8,n),128,0,stream>>>(raw.p,w.p,w.p+200,p1.p); LAUNCH();
    stages.mark(batch_index,2,stream);
    fused_conv_pool<8,12,16,4,false><<<dim3(4,n),64,0,stream>>>(p1.p,w.p+208,w.p+3408,p2.p); LAUNCH();
    stages.mark(batch_index,3,stream);
    tiled_dense<256,64,true><<<dim3(4,(n+15)/16),dim3(16,16),0,stream>>>(p2.p,w.p+3424,w.p+19808,f1.p,n); LAUNCH();
    stages.mark(batch_index,4,stream);
    tiled_dense<64,10,false><<<dim3(1,(n+15)/16),dim3(16,16),0,stream>>>(f1.p,w.p+19872,w.p+20512,z.p,n); LAUNCH();
    stages.mark(batch_index,5,stream);
    inference_argmax<<<blocks(n),T,0,stream>>>(z.p,pred.p,n); LAUNCH();
    stages.mark(batch_index,6,stream);
}
