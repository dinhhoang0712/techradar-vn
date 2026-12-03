const fs = require("fs");
const path = require("path");
const MarkdownIt = require(path.join(process.env.TECHRADAR_REPORT_NODE_MODULES, "markdown-it"));
const pptxgen = require(path.join(process.env.TECHRADAR_REPORT_NODE_MODULES, "pptxgenjs"));

const root = path.resolve(__dirname, "../..");
const outDir = __dirname;
const chapters = [
  ["00-final-research-report.md", "Báo cáo nghiên cứu tổng hợp"],
  ...[
    ["03-data-engineering.md", "Chuyên đề 03 — Data Engineering"],
    ["04-knowledge-graph.md", "Chuyên đề 04 — Knowledge Graph"],
    ["05-hybrid-graph-rag.md", "Chuyên đề 05 — Hybrid Graph RAG"],
    ["06-ai-ml-analysis.md", "Chuyên đề 06 — AI/ML"],
    ["09-experimental-evaluation.md", "Chuyên đề 09 — Đánh giá thực nghiệm"],
    ["10-optimization-and-research-gaps.md", "Chuyên đề 10 — Tối ưu và khoảng trống nghiên cứu"],
  ],
  ["11-technical-evidence-index.md", "Chỉ mục bằng chứng kỹ thuật"],
  ["14-runtime-fixes-addendum.md", "Phụ lục runtime: sửa lỗi và retrain"],
  ["15-live-demo-and-evidence.md", "Demo localhost và bằng chứng trực quan"],
  ["16-clustering-label-failure-and-fix.md", "Phụ lục sự cố clustering: nguyên nhân gốc và sửa lỗi"],
  ["../AI_PLATFORM.md", "Tài liệu nền tảng AI"],
];

const md = new MarkdownIt({ html: true, linkify: true, typographer: true });
const preface = fs.readFileSync(path.join(__dirname, "FINAL-REPORT-PREFACE.md"), "utf8");
const sections = chapters.map(([rel, title]) => {
  const content = fs.readFileSync(path.resolve(__dirname, rel), "utf8");
  return `<section class="chapter"><div class="chapter-label">${title}</div>${md.render(content)}</section>`;
});
const source = `# TechRadar VN — Báo cáo nghiên cứu Hybrid Graph RAG\n\n> Bản tổng hợp học thuật tiếng Việt · Chốt bằng chứng runtime: 03-12-2026\n\n${preface}\n\n---\n\n${sections.map((s, i) => `<!--CHAPTER_${i}-->\n${s}`).join("\n\n")}`;
fs.writeFileSync(path.join(outDir, "FINAL_THESIS_REPORT.md"), source, "utf8");

const html = `<!doctype html><html lang="vi"><head><meta charset="utf-8">
<title>TechRadar VN — Báo cáo nghiên cứu Hybrid Graph RAG</title>
<style>
@page { size: A4; margin: 15mm 15mm 15mm; }
* { box-sizing:border-box }
body { color:#182136; font:9.8pt/1.35 "Aptos","Arial",sans-serif; max-width:920px; margin:30px auto; padding:0 20px; }
h1 { font-size:23pt; line-height:1.16; color:#102b50; border-bottom:2px solid #3c7ee8; padding-bottom:7px; page-break-after:avoid; }
h2 { font-size:15.5pt; color:#164d82; margin-top:18px; page-break-after:avoid; }
h3 { font-size:12pt; color:#286493; page-break-after:avoid; }
p { text-align:justify; margin:5px 0 7px; }
blockquote { border-left:4px solid #4e83cc; background:#f3f7fc; margin:12px 0; padding:8px 14px; color:#31435c; }
table { border-collapse:collapse; width:100%; font-size:8.4pt; margin:9px 0; }
th,td { border:1px solid #c9d4e4; padding:6px 7px; vertical-align:top; }
th { background:#eaf1fa; color:#133d69; }
img { display:block; max-width:100%; max-height:205mm; height:auto; object-fit:contain; margin:8px auto 12px; }
li { margin:3px 0; }
pre { white-space:pre-wrap; overflow-wrap:anywhere; background:#f3f5f8; padding:9px; font-size:8.3pt; }
code { font-family:Consolas,monospace; font-size:0.92em; }
hr { border:0; border-top:1px solid #d5dfec; margin:22px 0; }
.chapter { page-break-before:always; }
.chapter-label { color:#75839a; text-transform:uppercase; letter-spacing:.12em; font-size:9pt; padding-bottom:7px; border-bottom:1px solid #ccd8e8; margin-bottom:17px; }
.chapter h1:first-of-type { margin-top:4px; }
.cover { min-height:245mm; display:flex; flex-direction:column; justify-content:center; page-break-after:always; text-align:center; }
.cover h1 { border:0; font-size:34pt; }
.cover h2 { color:#306ba4; }
.cover p { text-align:center; }
.muted { color:#5c6d84; }
@media print { body { max-width:none; margin:0; padding:0; } a { color:inherit; text-decoration:none; } }
</style></head><body>
<div class="cover"><p class="muted">BÁO CÁO NGHIÊN CỨU VÀ KIỂM TOÁN KỸ THUẬT</p>
<h1>TECHRADAR VN</h1><h2>Phân tích xu hướng công nghệ và thị trường tuyển dụng IT Việt Nam bằng Hybrid Graph RAG</h2>
<p>Vector Search · Knowledge Graph · Reranking · LLM Grounding</p><p style="margin-top:80px">Môn học: Giới thiệu Trí tuệ nhân tạo</p>
<p>Nhóm: ........................................................</p><p>Giảng viên: ....................................................</p>
<p>03 tháng 12 năm 2026</p></div>
${md.render(preface)}
${sections.join("\n")}
</body></html>`;
fs.writeFileSync(path.join(outDir, "FINAL_THESIS_REPORT.html"), html, "utf8");

const pptx = new pptxgen();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "TechRadar VN";
pptx.subject = "Hybrid Graph RAG — nghiên cứu và demo";
pptx.title = "TechRadar VN — Hybrid Graph RAG";
pptx.company = "TechRadar VN";
pptx.lang = "vi-VN";
pptx.theme = {
  headFontFace: "Aptos Display", bodyFontFace: "Aptos", lang: "vi-VN",
};
const C = { bg:"0B1020", panel:"151D32", blue:"4F9CF9", cyan:"35B8E8", purple:"A989FF", white:"F3F6FF", text:"C5CEE5", muted:"96A4C2", green:"38CFA2", orange:"FFB454" };
function base(title, subtitle="") {
  const s = pptx.addSlide(); s.background = { color:C.bg };
  s.addText(title, {x:.55,y:.35,w:12.2,h:.6,fontFace:"Aptos Display",fontSize:25,bold:true,color:C.white,margin:0});
  s.addShape(pptx.ShapeType.line,{x:.55,y:1.08,w:12.1,h:0,line:{color:C.blue,width:1.5}});
  if (subtitle) s.addText(subtitle,{x:.58,y:1.17,w:12,h:.35,fontSize:11,color:C.muted,margin:0});
  s.addText("TechRadar VN  ·  03.12.2026",{x:.55,y:7.13,w:11.9,h:.2,fontSize:8,color:"7785A5",margin:0,align:"right"});
  return s;
}
function bullets(s, lines, x=.8,y=1.75,w=11.7,h=4.9,size=21) {
  s.addText(lines.map(t=>({text:t,options:{bullet:{indent:size},hanging:4,breakLine:true}})),{x,y,w,h,fontFace:"Aptos",fontSize:size,color:C.text,breakLine:false,paraSpaceAfterPt:13,margin:.08,valign:"mid",fit:"shrink"});
}
function imageSlide(title, img, caption, subtitle="") {
  const s=base(title,subtitle);
  s.addImage({path:path.join(__dirname,img),x:.8,y:1.65,w:11.75,h:4.9,sizingContain:true});
  s.addText(caption,{x:.85,y:6.62,w:11.5,h:.35,fontSize:10,color:C.muted,align:"center",margin:0,fit:"shrink"});
  return s;
}
{
  const s=pptx.addSlide();s.background={color:C.bg};
  s.addShape(pptx.ShapeType.rect,{x:0,y:0,w:13.333,h:7.5,fill:{color:C.bg},line:{color:C.bg}});
  s.addText("TECHRADAR VN",{x:.8,y:1.25,w:11.8,h:.72,fontSize:38,bold:true,color:C.white,align:"center"});
  s.addText("Phân tích xu hướng công nghệ và thị trường tuyển dụng IT Việt Nam\nbằng Hybrid Graph RAG",{x:1.25,y:2.2,w:10.8,h:1.2,fontSize:25,color:C.blue,align:"center",breakLine:false,fit:"shrink"});
  s.addText("Vector Search  ·  Knowledge Graph  ·  Reranking  ·  LLM Grounding",{x:1,y:3.7,w:11.3,h:.45,fontSize:16,color:C.text,align:"center"});
  s.addText("Môn học: Giới thiệu Trí tuệ nhân tạo  |  03/12/2026",{x:1,y:5.5,w:11.3,h:.35,fontSize:14,color:C.muted,align:"center"});
  s.addText("Nhóm: ................................",{x:1,y:6.1,w:11.3,h:.3,fontSize:13,color:C.muted,align:"center"});
}
let s=base("Bài toán nghiên cứu","Dữ liệu thực tế, câu hỏi nhiều thực thể và yêu cầu trả lời có bằng chứng");
bullets(s,["Dữ liệu tuyển dụng và tin công nghệ phân tán, không đồng nhất, thay đổi theo thời gian.","Tìm kiếm từ khóa khó kết nối bài viết, công nghệ, công ty, kỹ năng và việc làm.","LLM thuần có nguy cơ trả lời trôi chảy nhưng thiếu bằng chứng cập nhật.","Câu hỏi: phối hợp vector, graph và analytics ra sao để tăng độ phù hợp mà vẫn kiểm soát nhiễu và latency?"]);
s=base("Mục tiêu và ranh giới đánh giá");
bullets(s,["Trọng tâm: kiến trúc Hybrid Graph RAG đã hiện thực trong TechRadar VN.","Tách source/config, runtime demo và artifact benchmark thành các bằng chứng riêng.","Đo retrieval, grounding, khả năng abstain, latency và chi phí bằng thiết kế có kiểm soát.","Không suy ra hiệu quả tổng quát từ healthcheck hoặc vài câu hỏi demo."]);
imageSlide("Kiến trúc hệ thống","../images/architecture.png","Spring WebFlux điều phối giao diện tới dịch vụ RAG, ML và datastore.");
s=base("Nền dữ liệu và Knowledge Graph");
bullets(s,["Bronze: lưu raw objects và catalog; Silver: chuẩn hóa dữ liệu; Gold: analytics và graph enrichment.","Graph gồm Technology, Article, Job, Company, Skill, Location và quan hệ tương ứng.","Chat dùng Neo4j vector index; Qdrant chạy pipeline vector riêng.","Chất lượng retrieval phụ thuộc freshness, entity resolution và graph coverage."]);
imageSlide("Hybrid Graph RAG","../images/graph-rag.png","Vector retrieval + truy vấn graph/SQL được chọn theo entity và intent.");
s=base("Pipeline truy vấn","Từ query tới câu trả lời có sources/metadata");
bullets(s,["Trích entity và intent bằng alias, pattern và Vietnamese NER.","Rule selector luôn bật vector; graph, expansion và SQL bật khi có tín hiệu phù hợp.","Các nhánh đã chọn chạy song song; expansion giới hạn depth và kích thước.","BGE reranker xếp hạng riêng từng loại evidence; prompt builder ghép context trước khi gọi LLM."],.8,1.65,11.8,4.9,19);
s=base("Thành phần AI cụ thể");
bullets(s,["Embedding truy vấn/bài viết: multilingual E5; chat vector index nằm trong Neo4j.","Reranking: BGE reranker ONNX, ngưỡng source 0.40 và top-K cấu hình 5.","Strategy selector là rule-based, không phải mô hình học máy.","Sources có trong response; chưa có kiểm tra tự động từng claim của câu trả lời."],.8,1.7,11.8,4.8,20);
imageSlide("Demo: dashboard localhost","assets/runtime-dashboard.png","Ảnh chụp từ ứng dụng đang chạy ngày 03/12/2026.");
imageSlide("Demo: Knowledge Graph Explorer","assets/runtime-graph-explorer.png","151 node hiển thị ở trạng thái lọc mặc định; layout không biểu diễn quan hệ nhân quả.");
imageSlide("Demo: câu hỏi React và Vue","assets/runtime-chat-hybrid-rag.png","Ba nguồn được trả về; câu trả lời có cảnh báo thiếu dữ liệu nhưng cũng chứa suy luận vượt evidence.");
s=base("Demo: thiếu chuỗi thời gian tuyển dụng");
bullets(s,["Câu hỏi: nhu cầu tuyển dụng Python thay đổi thế nào trong sáu tháng gần đây?","HTTP 200; strategy bật graph depth 1 và SQL analytics; analytics_count = 0.","Mô hình nói rõ không có thống kê so sánh để kết luận tăng hoặc giảm.","Một ví dụ abstention phù hợp không chứng minh reliability cho toàn bộ tập câu hỏi."],.8,1.7,11.8,4.8,20);
imageSlide("Clustering snapshot runtime","assets/clustering-runtime.svg","2026-12-03-1135 · 167 technology có nhãn; 117 thuộc 12 cụm, 50 noise.");
 s=base("Clustering labeling failure: root cause and fix");
 bullets(s,["12 membership clusters nhưng cả 12 label là UNLABELED, confidence=0, is_coherent=false.","Artifact ghi Groq 404 cho model llama-3.3-70b-versatile; UI lọc coherent=true theo mặc định nên rỗng.","Đổi model sang openai/gpt-oss-120b; kiểm tra model active và JSON output.","Chạy labeling-only trên snapshot hiện hành; cập nhật MinIO/cache; membership không thay đổi.","Kết quả: 9 LLM-coherent, 3 Mixed/Noise, 0 UNLABELED; chưa có expert validation."],.8,1.5,11.8,5.1,18);
imageSlide("Clustering UI sau khi khắc phục","assets/runtime-clustering.png","API trả 9 nhãn coherent và UI hiển thị 9 thẻ trên snapshot đang phục vụ.");
imageSlide("RAG ablation đã lưu","assets/ablation-metrics.svg","Artifact 24/07/2026; 13 query mỗi biến thể; proxy nội bộ, không phải RAGAS.");
s=base("Đọc đúng kết quả thực nghiệm");
bullets(s,["Full: faithfulness proxy 0.5487; relevancy proxy 0.9087; latency trung bình 15.725 s.","Faithfulness là word overlap; relevancy là cosine embedding.","Bốn biến thể × 13 query, ground truth chưa được domain expert duyệt đầy đủ.","Chưa có repeated runs/CI/kiểm soát đủ để kết luận ưu thế tổng quát."],.8,1.7,11.8,4.8,20);
s=base("Threats to validity");
bullets(s,["Construct: proxy không tương đương đánh giá chuyên gia/RAGAS.","Internal: LLM stochasticity, cache, cấu hình và snapshot có thể gây nhiễu.","External: câu hỏi/corpus riêng không đại diện toàn thị trường IT Việt Nam.","Evidence: quan hệ graph nhiễu và citations chưa kiểm chứng claim-level.","Operational: HTTP 200 không chứng minh chất lượng answer hay khả năng chịu tải."],.8,1.6,11.8,5.0,19);
s=base("Thiết kế đánh giá tiếp theo");
bullets(s,["Paired ablation: vector-only → +graph → +SQL → +expansion → +reranker.","Phân tầng query: lookup, comparison, multi-hop, analytics, out-of-scope.","Metrics: Recall@K, MRR/nDCG, context precision/recall, claim faithfulness, abstention.","Báo p50/p95 latency, token/cost, bootstrap CI và ít nhất 3 lần chạy.","Hai người chấm độc lập, adjudication và giữ cố định corpus/model/prompt."],.8,1.55,11.8,5.0,18);
s=base("Kết luận");
bullets(s,["TechRadar có pipeline Hybrid Graph RAG tích hợp và demo localhost hoạt động.","Demo thể hiện retrieval có nguồn và đồng thời bộc lộ rủi ro suy luận vượt evidence.","Clustering runtime đã phục vụ snapshot mới; số lượng cụm không tự chứng minh chất lượng.","Ưu tiên nghiên cứu: chất lượng graph, claim grounding và paired evaluation có kiểm soát."],.8,1.7,11.8,4.8,20);
s=base("Tài liệu tham khảo nền");
bullets(s,["Lewis et al. (2020), Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks.","Karpukhin et al. (2020), Dense Passage Retrieval for Open-Domain Question Answering.","Khattab & Zaharia (2020), ColBERT.","Edge et al. (2024), From Local to Global: A Graph RAG Approach.","Es et al. (2023), RAGAS; Campello et al. (2013), density-based clustering."],.8,1.55,11.8,4.9,18);
s=base("Trao đổi");
s.addText("Cần dữ liệu nào và tiêu chuẩn bằng chứng nào trước khi hệ thống kết luận một công nghệ đang tăng/giảm nhu cầu tuyển dụng?",{x:1.1,y:2.4,w:11.1,h:1.7,fontSize:28,bold:true,color:C.white,align:"center",valign:"mid",fit:"shrink"});

pptx.writeFile({ fileName: path.join(outDir, "TechRadar_Hybrid_Graph_RAG_Presentation.pptx") });
