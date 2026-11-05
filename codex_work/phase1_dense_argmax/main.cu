// Independent research executable; never edits root source/config/model/results.
#define main phase1_frozen_entry
#include "baseline/main.cu"
#undef main
#include "dense_argmax.cuh"

struct Phase1Result {
    std::vector<int> predictions;
    float gpu_ms;
};
Phase1Result phase1_pipeline(const std::vector<float>& input,const std::vector<float>& weights,
                            int n,int batch,bool candidate) {
    require(n>0 && input.size()==size_t(n)*784,"invalid phase1 input");
    require(batch>0 && batch<=10000,"invalid phase1 batch");
    batch=std::min(batch,n);
    Phase1Net net(batch); net.state.w.put(weights);
    Pinned<float> host_input(input.size()); Pinned<int> result(n);
    std::copy(input.begin(),input.end(),host_input.p);
    InferenceStream queue; auto stream=queue.stream;
    int warm=std::min(512,n);
    for(int base=0;base<warm;base+=batch) {
        int b=std::min(batch,warm-base);
        CUDA(cudaMemcpyAsync(net.state.raw.p,host_input.p+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice,stream));
        net.forward(b,candidate,stream);
    }
    CUDA(cudaStreamSynchronize(stream));
    Events timer;
    CUDA(cudaEventRecord(timer.begin,stream));
    for(int base=0;base<n;base+=batch) {
        int b=std::min(batch,n-base);
        CUDA(cudaMemcpyAsync(net.state.raw.p,host_input.p+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice,stream));
        net.forward(b,candidate,stream);
        CUDA(cudaMemcpyAsync(result.p+base,net.state.pred.p,b*sizeof(int),cudaMemcpyDeviceToHost,stream));
    }
    CUDA(cudaEventRecord(timer.end,stream)); CUDA(cudaEventSynchronize(timer.end));
    float ms; CUDA(cudaEventElapsedTime(&ms,timer.begin,timer.end));
    return {std::vector<int>(result.p,result.p+n),ms};
}

#ifdef PHASE1_TEST
#include "tests.cuh"
#endif

int main(int argc,char** argv) {
    try {
        check_platform();
#ifdef PHASE1_TEST
        require(argc==1 || argc==2,"usage: phase1_cuda_tests [model_dir]");
        phase1_tests(argc==2?argv[1]:nullptr);
#else
        require(argc==7,"usage: infer images.f32 N C H W K");
        int n=integer(argv[2],1,1000000,"N");
        require(integer(argv[3],1,1,"C")==1 && integer(argv[4],28,28,"H")==28 &&
                integer(argv[5],28,28,"W")==28 && integer(argv[6],10,10,"K")==10,"MNIST shape required");
        const char* backend=std::getenv("CNN_BACKEND");
        require(!backend || std::string(backend)=="fused","Phase 1 fixes CNN_BACKEND=fused");
        const char* dir=std::getenv("COURSE_MODEL_DIR"); require(dir && *dir,"COURSE_MODEL_DIR is required");
        const char* override_variant=std::getenv("PHASE1_VARIANT");
        std::string variant=override_variant?override_variant:PHASE1_DEFAULT_VARIANT;
        require(variant=="reference" || variant=="dense_argmax","invalid PHASE1_VARIANT");
        int batch=std::min(n,env_int("CNN_INFER_BATCH",1024,1,10000));
        auto input=read_binary<float>(argv[1],size_t(n)*784); check_images(input);
        auto result=phase1_pipeline(input,read_model(dir),n,batch,variant=="dense_argmax");
        cudaDeviceProp prop{}; CUDA(cudaGetDeviceProperties(&prop,0));
        std::cerr<<std::setprecision(9)<<"{\"phase1_schema\":1,\"samples\":"<<n
                 <<",\"backend\":\"fused\",\"variant\":\""<<variant<<"\",\"batch\":"<<batch
                 <<",\"warmup_samples\":"<<std::min(512,n)<<",\"h2d_forward_d2h_ms\":"<<result.gpu_ms
                 <<",\"device_name\":\""<<prop.name<<"\",\"sm_count\":"<<prop.multiProcessorCount
                 <<",\"visible_memory_bytes\":"<<prop.totalGlobalMem<<",\"async_engine_count\":"<<prop.asyncEngineCount
                 <<",\"concurrent_kernels\":"<<prop.concurrentKernels<<",\"kernels_per_batch\":"
                 <<(variant=="dense_argmax"?4:5)<<"}\n";
        std::ostringstream out; for(int prediction:result.predictions) out<<prediction<<"\n";
        std::cout<<out.str(); require(bool(std::cout),"prediction stdout write failed");
#endif
        return 0;
    } catch(const std::exception& e) { std::cerr<<"error: "<<e.what()<<"\n"; return 1; }
}
