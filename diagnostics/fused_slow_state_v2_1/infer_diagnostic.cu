// Isolated diagnostic entry point. Never compile or include root CMake.
#ifndef APP_INFER
#error APP_INFER=1 is required
#endif
#ifndef GPU_STAGE_EVENTS
#error GPU_STAGE_EVENTS must be explicitly 0 or 1
#endif
#if GPU_STAGE_EVENTS != 0 && GPU_STAGE_EVENTS != 1
#error invalid GPU_STAGE_EVENTS
#endif
#define main frozen_entrypoint_do_not_call
#include "frozen/main.cu"
#undef main
#include <cctype>

namespace diagnostic {
constexpr int N=10000, BATCH=512, BATCHES=20;
constexpr const char* BASE="94a604bd387207f9659aa915770a234b0def6510";
using Clock=std::chrono::steady_clock;
// New event owners check destruction explicitly; destructors retain best-effort cleanup.
bool cleanup_failed=false;
void cleanup(cudaError_t rc) noexcept { if(rc!=cudaSuccess) cleanup_failed=true; }
struct TotalEvents {
    cudaEvent_t begin=nullptr, end=nullptr;
    TotalEvents() {
        CUDA(cudaEventCreate(&begin));
        try { CUDA(cudaEventCreate(&end)); }
        catch(...) { cleanup(cudaEventDestroy(begin)); begin=nullptr; throw; }
    }
    void close() {
        auto a=begin, b=end; begin=nullptr; end=nullptr;
        auto ra=cudaEventDestroy(a); auto rb=cudaEventDestroy(b);
        CUDA(ra); CUDA(rb);
    }
    ~TotalEvents() { if(begin) cleanup(cudaEventDestroy(begin)); if(end) cleanup(cudaEventDestroy(end)); }
};
struct StageEvents {
#if GPU_STAGE_EVENTS
    std::array<cudaEvent_t,BATCHES*8> events{};
    StageEvents() {
        try { for(auto& event:events) CUDA(cudaEventCreateWithFlags(&event,cudaEventDefault)); }
        catch(...) { release(); throw; }
    }
    void release() noexcept {
        for(auto& event:events) if(event) { cleanup(cudaEventDestroy(event)); event=nullptr; }
    }
    ~StageEvents() { release(); }
    void close() {
        cudaError_t first=cudaSuccess;
        for(auto& event:events) if(event) {
            auto rc=cudaEventDestroy(event); event=nullptr;
            if(first==cudaSuccess && rc!=cudaSuccess) first=rc;
        }
        CUDA(first);
    }
    void mark(int batch,int boundary,cudaStream_t stream) {
        CUDA(cudaEventRecord(events.at(batch*8+boundary),stream));
    }
    float elapsed(int batch,int interval) const {
        float ms=0;
        CUDA(cudaEventElapsedTime(&ms,events.at(batch*8+interval),events.at(batch*8+interval+1)));
        require(std::isfinite(ms) && ms>=0,"invalid stage duration"); return ms;
    }
#else
    void mark(int,int,cudaStream_t) const noexcept {}
    void close() const noexcept {}
#endif
};
#include "diagnostic_forward.cuh"

std::string quote(const std::string& value) {
    std::ostringstream out; out<<'"';
    for(unsigned char c:value) {
        if(c=='"' || c=='\\') out<<'\\'<<char(c);
        else if(c<32 || c>=127) out<<"\\u00"<<std::hex<<std::setw(2)<<std::setfill('0')<<int(c)<<std::dec;
        else out<<char(c);
    }
    out<<'"'; return out.str();
}
struct Object {
    std::ostringstream out; bool first=true;
    Object() { out<<'{'; }
    void raw(const std::string& name,const std::string& value) {
        if(!first) out<<','; first=false; out<<quote(name)<<':'<<value;
    }
    void str(const std::string& name,const std::string& value) { raw(name,quote(value)); }
    template<class V> void number(const std::string& name,V value) {
        require(std::isfinite(double(value)),"nonfinite metadata");
        std::ostringstream s; s<<std::setprecision(17)<<value; raw(name,s.str());
    }
    std::string json() const { return out.str()+"}"; }
};
bool safe_visible(const std::string& value) {
    // Restricted character set only; no raw unusual values reach logs.
    if(value.size()>256) return false;
    for(unsigned char c:value) if(!(std::isalnum(c)||c==','||c=='-'||c=='/'||c=='_')) return false;
    return true;
}
std::string environment() {
    Object all;
    const char* names[]={"CUDA_VISIBLE_DEVICES","CUDA_DEVICE_ORDER","CUDA_MODULE_LOADING",
        "CUDA_LAUNCH_BLOCKING","CUDA_FORCE_PTX_JIT","CUDA_DISABLE_PTX_JIT","CUDA_CACHE_DISABLE",
        "CUDA_CACHE_PATH","CUDA_MPS_PIPE_DIRECTORY","CUDA_MPS_LOG_DIRECTORY"};
    for(const char* name:names) {
        Object item; const char* ptr=std::getenv(name); std::string value=ptr?ptr:"";
        item.str("state",!ptr?"unset":value.empty()?"set_empty":"set");
        bool path=std::string(name)=="CUDA_CACHE_PATH" || std::string(name)=="CUDA_MPS_PIPE_DIRECTORY" ||
                  std::string(name)=="CUDA_MPS_LOG_DIRECTORY";
        if(!ptr || value.empty() || path) item.raw("value","null");
        else {
            bool valid=false;
            std::string key=name;
            if(key=="CUDA_VISIBLE_DEVICES") valid=safe_visible(value);
            else if(key=="CUDA_DEVICE_ORDER") valid=value=="FASTEST_FIRST" || value=="PCI_BUS_ID";
            else if(key=="CUDA_MODULE_LOADING") valid=value=="EAGER" || value=="LAZY";
            else valid=value=="0" || value=="1";
            require(valid,"unsupported allowlisted environment value (redacted)"); item.str("value",value);
        }
        all.raw(name,item.json());
    }
    const char* blocking=std::getenv("CUDA_LAUNCH_BLOCKING");
    require(!blocking || std::string(blocking)!="1","CUDA_LAUNCH_BLOCKING=1 is forbidden");
    return all.json();
}
std::string optional_uuid(const cudaDeviceProp& properties) {
    // CUDA 12.6 runtime properties supply process-visible UUID; no Driver-API dependency.
    Object result; result.number("return_code",int(cudaSuccess));
    result.str("query","cudaGetDeviceProperties.uuid");
    std::ostringstream hex; bool nonzero=false;
    for(unsigned char c:properties.uuid.bytes) {
        nonzero=nonzero || c!=0;
        hex<<std::hex<<std::setw(2)<<std::setfill('0')<<int(c);
    }
    result.str("status",nonzero?"available":"unavailable");
    if(nonzero) result.str("value",hex.str()); else result.raw("value","null");
    return result.json();
}
std::string optional_pci(int ordinal) {
    char bus[64]{}; auto rc=cudaDeviceGetPCIBusId(bus,sizeof(bus),ordinal); Object result;
    result.number("return_code",int(rc));
    if(rc==cudaSuccess) { result.str("status","available"); result.str("value",bus); }
    else { result.str("status","unavailable"); result.raw("value","null"); }
    return result.json();
}
std::string device_metadata() {
    int ordinal=-1,count=0,runtime=0,driver=0; cudaDeviceProp p{};
    CUDA(cudaGetDevice(&ordinal)); CUDA(cudaGetDeviceCount(&count));
    CUDA(cudaGetDeviceProperties(&p,ordinal)); CUDA(cudaRuntimeGetVersion(&runtime));
    CUDA(cudaDriverGetVersion(&driver));
    Object d; d.number("logical_ordinal",ordinal); d.number("visible_device_count",count);
    d.str("name",p.name); d.number("cc_major",p.major); d.number("cc_minor",p.minor);
    d.number("sm_count",p.multiProcessorCount); d.number("total_global_memory_bytes",p.totalGlobalMem);
    d.number("async_engine_count",p.asyncEngineCount); d.number("concurrent_kernels",p.concurrentKernels);
    d.number("unified_addressing",p.unifiedAddressing); d.number("compute_mode",p.computeMode);
    d.number("cuda_runtime_version",runtime); d.number("cuda_driver_api_version",driver);
    d.raw("uuid",optional_uuid(p)); d.raw("pci_bus_id",optional_pci(ordinal));
    d.raw("nvidia_package_release","null"); d.str("nvidia_package_release_status","not_queried");
    return d.json();
}
void run(char** argv) {
    // Validate environment before CUDA initialization. No label path enters this process.
    std::string env=environment();
    require(std::getenv("CNN_BACKEND") && std::string(std::getenv("CNN_BACKEND"))=="fused","CNN_BACKEND=fused required");
    require(env_int("CNN_INFER_BATCH",BATCH,1,4096)==BATCH,"batch must be 512");
    const char* dir=std::getenv("COURSE_MODEL_DIR"); require(dir && *dir,"COURSE_MODEL_DIR required");
    check_platform();
    auto input=read_binary<float>(argv[1],size_t(N)*784); check_images(input);
    InferenceNet net(BATCH); net.w.put(read_model(dir));
    Pinned<float> host_input(input.size()); Pinned<int> result(N);
    std::copy(input.begin(),input.end(),host_input.p);
    InferenceStream queue; auto stream=queue.stream;
    StageEvents stages; // B's 160 objects precede the identical inner warmup.
    CUDA(cudaMemcpyAsync(net.raw.p,host_input.p,BATCH*784*sizeof(float),cudaMemcpyHostToDevice,stream));
    net.forward(BATCH,"fused",stream);
    CUDA(cudaStreamSynchronize(stream));
    TotalEvents total;
    CUDA(cudaEventRecord(total.begin,stream));
    const auto t0=Clock::now();
    for(int base=0,index=0;base<N;base+=BATCH,++index) {
        int b=std::min(BATCH,N-base);
        stages.mark(index,0,stream);
        CUDA(cudaMemcpyAsync(net.raw.p,host_input.p+size_t(base)*784,size_t(b)*784*sizeof(float),cudaMemcpyHostToDevice,stream));
        stages.mark(index,1,stream);
        diagnostic_forward(net,b,stream,stages,index);
        CUDA(cudaMemcpyAsync(result.p+base,net.pred.p,b*sizeof(int),cudaMemcpyDeviceToHost,stream));
        stages.mark(index,7,stream);
    }
    CUDA(cudaEventRecord(total.end,stream));
    const auto t1=Clock::now();
    const auto w0=Clock::now();
    CUDA(cudaEventSynchronize(total.end));
    const auto w1=Clock::now();
    float full=0; CUDA(cudaEventElapsedTime(&full,total.begin,total.end));
    require(std::isfinite(full) && full>0,"invalid full-path time");
    double stage_sum=0; std::ostringstream stage_json; stage_json<<'[';
#if GPU_STAGE_EVENTS
    const char* labels[]={"h2d","conv1_relu_pool","conv2_relu_pool","fc1_relu","fc2","argmax","d2h"};
    for(int b=0;b<BATCHES;++b) for(int s=0;s<7;++s) {
        float ms=stages.elapsed(b,s); stage_sum+=ms;
        if(b || s) stage_json<<',';
        Object entry; entry.number("batch_index",b); entry.number("batch_size",b==19?272:512);
        entry.str("stage",labels[s]); entry.number("ms",ms); stage_json<<entry.json();
    }
#endif
    stage_json<<']';
    const auto device=device_metadata(); // All queries outside elapsed/host timed regions.
    stages.close(); total.close();
    Object record;
    record.str("record_type","fused_diagnostic"); record.number("schema_version",1);
    record.str("variant",GPU_STAGE_EVENTS?"B":"A"); record.str("source_base_commit",BASE);
    record.str("backend","fused"); record.number("N",N); record.number("batch",BATCH);
    record.number("warmup_samples",512); record.number("measured_batches",BATCHES);
    record.number("tail_batch_size",272); record.number("stream_count",1);
    record.str("stream_flags","cudaStreamNonBlocking"); record.str("event_flags","cudaEventDefault");
    record.number("total_event_count",2); record.number("stage_count",GPU_STAGE_EVENTS?160:0);
    record.raw("shared_host_timestamps","true");
    record.number("full_path_ms",full); record.number("h2d_forward_d2h_ms",full);
    record.number("enqueue_ms",std::chrono::duration<double,std::milli>(t1-t0).count());
    record.number("completion_wait_ms",std::chrono::duration<double,std::milli>(w1-w0).count());
#if GPU_STAGE_EVENTS
    record.raw("stage_times",stage_json.str()); record.number("stage_sum_ms",stage_sum);
    record.number("timeline_residual_ms",double(full)-stage_sum);
#else
    record.raw("stage_times","null"); record.raw("stage_sum_ms","null"); record.raw("timeline_residual_ms","null");
#endif
    record.raw("device",device); record.raw("environment",env);
    std::ostringstream output;
    for(int i=0;i<N;++i) output<<result.p[i]<<'\n';
    std::cerr<<record.json()<<'\n'; require(bool(std::cerr),"stderr write failed");
    std::cout<<output.str(); require(bool(std::cout),"stdout write failed");
}
} // namespace diagnostic
int main(int argc,char** argv) {
    try {
        require(argc==7,"usage: infer_diagnostic images.f32 10000 1 28 28 10");
        require(integer(argv[2],10000,10000,"N")==10000 && integer(argv[3],1,1,"C")==1 &&
                integer(argv[4],28,28,"H")==28 && integer(argv[5],28,28,"W")==28 &&
                integer(argv[6],10,10,"K")==10,"fixed official test shape required");
        diagnostic::run(argv);
        require(!diagnostic::cleanup_failed,"diagnostic event cleanup failed");
        return 0;
    } catch(const std::exception&) {
        // No potentially sensitive argv/path/environment appears in exception logs.
        std::cerr<<"diagnostic_error: mandatory validation or CUDA operation failed\n";
        return 1;
    }
}
