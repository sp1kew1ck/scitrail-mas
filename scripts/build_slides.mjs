import fs from "node:fs/promises";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = fileURLToPath(new URL("../", import.meta.url));
const dist = path.join(root, "submission");
const staging = path.join(root, "private", "slide-preview");
await fs.mkdir(staging, { recursive: true });
const runtime = process.env.SCITRAIL_PRESENTATION_NODE_MODULES;
const require = createRequire(runtime ? path.join(runtime, "scitrail-loader.cjs") : import.meta.url);
const { Presentation, PresentationFile } = await import(pathToFileURL(require.resolve("@oai/artifact-tool")).href);

const metrics = JSON.parse(await fs.readFile(path.join(dist, "metrics.json"), "utf8"));
const analysis = JSON.parse(await fs.readFile(path.join(dist, "analysis.json"), "utf8"));
const m = Object.fromEntries(metrics.map(x => [x.mode, x]));
const saved = 1 - m.mixed.equivalent_cny / m.large.equivalent_cny;
const c = { ink: "#152C41", teal: "#087269", muted: "#476379", border: "#C5D6DE", pale: "#EDF6F4", paper: "#FCFDFD", dark: "#102C3D" };
const font = "Microsoft YaHei";
const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const rehearsal = [];

function text(slide, name, value, x, y, w, h, pt, opts = {}) {
  const el = slide.shapes.add({
    name, geometry: "textbox", position: { left:x, top:y, width:w, height:h },
    fill:"none", line:{ style:"solid", fill:"none", width:0 },
  });
  el.text = value;
  el.text.style = {
    typeface:font, fontSize: pt + "pt", color: opts.color ?? c.ink, bold: opts.bold ?? false,
    alignment:opts.align ?? "left", verticalAlignment:"top", insets:{left:0,right:0,top:0,bottom:0},
    autoFit:"none",
  };
  return el;
}
function rect(slide, name, x,y,w,h,fill) {
  return slide.shapes.add({ name, geometry:"rect", position:{left:x,top:y,width:w,height:h},
    fill, line:{style:"solid",fill:"none",width:0} });
}
function slide(title, subtitle) {
  const s = presentation.slides.add();
  s.background.fill = c.paper;
  text(s,"Title",title,65,52,1150,70,32,{bold:true});
  text(s,"Subtitle",subtitle,65,127,1150,45,17,{color:c.muted});
  const number = presentation.slides.items.length;
  text(s,"Footer","Scitrail-MAS",65,657,280,27,11,{color:c.muted});
  text(s,"Folio",String(number).padStart(2,"0"),1110,656,103,30,11,{color:c.muted,align:"right"});
  return s;
}
function notes(slide, title, speech, links=[]) {
  slide.speakerNotes.text = [speech, ...links].join("\n\n");
  rehearsal.push({title,speech});
}
function cell(slide, title, body, x, y, w) {
  text(slide,"Panel heading",title,x,y,w,45,21,{bold:true,color:c.teal});
  text(slide,"Explanation",body,x,y+55,w,123,18);
}
function image(slide,file,x,y,w,h) {
  return fs.readFile(file).then(bytes => slide.images.add({
    blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:"image/png",
    alt:"四组云端成本与任务成功率、记忆一致性散点图",fit:"contain",position:{left:x,top:y,width:w,height:h},
  }));
}
const cover = presentation.slides.add();
cover.background.fill = c.dark;
rect(cover,"Accent",72,137,76,6,"#69C6B9");
text(cover,"Course","高级人工智能课程大作业",72,87,1100,40,19,{color:"#C8E7E2"});
text(cover,"Title","科研代码仓库的实验链路追踪\n与文档生成",72,191,1120,180,43,{color:"#FFFFFF",bold:true});
text(cover,"Subtitle","大小模型多智能体协同与共享记忆管理",72,420,1070,70,25,{color:"#C8E7E2"});
text(cover,"Project name","Scitrail-MAS",72,612,1050,44,18,{color:"#A4D7D1"});
notes(cover,"开场","大家好，我们介绍的是科研代码仓库的实验链路追踪。想象一下，读到一个科研仓库，训练脚本默认十二层，实验配置写了六层，而命令指定两层。如果又从 checkpoint 恢复，实际构造多少层还要继续看恢复逻辑。这个例子说明，想准确说明一次科研实验，需要把启动配置和跨文件实现连接起来。我们考察大小模型如何在这一过程中协作。");

const task = slide("一个用例追踪一次指定实验", "输入为固定提交、目标运行命令和两项论文方法");
const steps = [
  ["入口与配置","脚本默认值、覆盖顺序和生效值"],
  ["数据流","载入、预处理和批次布局"],
  ["模型与损失","实例化、前向和实际损失"],
  ["训练与论文","更新、产物和方法条件"],
  ["文档与回查","启动验证、四份文档、引用检查"],
];
steps.forEach(([title,body],i)=>{
  const y=194+i*83;
  rect(task,"row-rule",70,y+61,1139,1,c.border);
  text(task,"Stage",String(i*3+1)+"–"+String(i*3+3),74,y+2,117,43,21,{color:c.teal,bold:true});
  text(task,"Panel heading",title,207,y+3,290,42,21,{bold:true});
  text(task,"Output",body,515,y+7,690,39,18,{color:c.muted});
});
notes(task,"任务与用例","每个用例给一个固定版本、一个目标命令和两项论文方法。第一段解析入口和配置，第二段确定数据进模型之前如何变化，第三段定位真实实例、前向和损失，第四段追踪训练、输出和论文映射，最后统一检查文档与引用。三个代码族各四个案例，覆盖配置覆盖、分支、过时说明和方法条件。我们先在开发例验证评分器能够分辨错误的生效值与残留旧值的关系图。这里所说的运行验证主要是受控配置探针。");

const mechanism = slide("共享记忆记录作用域、证据与版本", "小模型先处理，出现三类冲突时才升级");
cell(mechanism,"勘查 Agent","沿阶段目标检索代码，提交带行号证据的候选事实",66,211,345);
cell(mechanism,"核验 Agent","核对作用域与探针结果，遇到实质冲突时独立复核",468,211,340);
cell(mechanism,"文档 Agent","引用有效事实版本，生成说明、运行指南和关系图",876,211,345);
rect(mechanism,"Memory panel",66,442,1147,153,c.pale);
text(mechanism,"Panel heading","触发条件",88,459,290,42,22,{bold:true,color:c.teal});
text(mechanism,"Signals","互斥结论、补查后证据仍不足、探针与候选值矛盾",88,512,1105,55,23);
notes(mechanism,"协作机制","每条事实有仓库版本和实验范围，还有证据、状态、版本与依赖。勘查角色提交事实，核验角色把它与代码和探针对照，文档角色用这些事实写说明。当前阶段只取有关事实和未解决的问题，完整历史保存在外部。如果候选值互相冲突、补查后仍缺关键证据，或者探针给出不同结果，就进入复核。强模型先独立看证据，然后控制器比较它的答案和原有事实。修订时保留旧版本，并让引用旧版本的事实和文档进入重查。");

const protocol = slide("四组共享同一任务与评分协议", "三个代码族，12 个正式用例，48 条完整轨迹");
const treatments = [
  ["全小","本地 Qwen 处理首答与复核"],
  ["全大","百炼 DeepSeek Flash 处理首答与复核"],
  ["混合","Qwen 首答，证据冲突触发 Flash"],
  ["记忆消融","沿用混合路由，关闭自动依赖失效"],
];
treatments.forEach(([label,desc],i)=>{
  const y=205+i*79;
  text(protocol,"Group",label,78,y,255,51,23,{bold:true,color:i===2?c.teal:c.ink});
  text(protocol,"Protocol",desc,374,y+3,820,47,20);
  rect(protocol,"row-rule",75,y+56,1128,1,c.border);
});
notes(protocol,"实验对照","四组用的是同一批用例、相同的证据、阶段和评分器。全小和全大固定使用一个模型，混合按冲突升级。最后一组沿用混合路由，关闭事实修订时的自动失效。成功标准要求入口、生效配置、数据、模型、前向、损失、论文映射和命令通过，同时检查图边和文档引用。记忆用五个检查点的集合 F1 衡量，每个用例单独计算，再做平均。");

const results = slide("混合组的费用与成功率", "费用统一按百炼北京忙时公开原价折算");
const cols = [74,316,508,753,990];
const heads = ["组别","任务成功","记忆 F1","大模型比例","折算费用"];
heads.forEach((label,i)=>text(results,"Column heading",label,cols[i],191,200,43,17,{bold:true,color:c.teal}));
metrics.forEach((x,i)=>{
  const y=251+i*68;
  if(x.mode==="mixed") rect(results,"Mixed emphasis",62,y-9,1152,58,c.pale);
  [x.name,x.pass+"/12",x.memory_f1.toFixed(3),(100*x.strong_call_ratio).toFixed(1)+"%","¥"+x.equivalent_cny.toFixed(3)]
    .forEach((label,j)=>text(results,"Metric "+label,label,cols[j],y,206,44,21,{bold:x.mode==="mixed"}));
  rect(results,"row-rule",65,y+44,1145,1,c.border);
});
text(results,"Cost comparison","混合组较全大组的云端等价费用低 "+(saved*100).toFixed(1)+"%",74,557,1120,44,22,{bold:true,color:c.teal});
notes(results,"主要结果",
  "结果表里，混合组通过十二例中的"+m.mixed.pass+"例，全小组通过"+m.small.pass+"例，全大组通过"+m.large.pass+"例。混合组的记忆一致性为"+m.mixed.memory_f1.toFixed(3)+"，强模型调用占"+(100*m.mixed.strong_call_ratio).toFixed(1)+"个百分点。这里用北京忙时公开原价做同口径折算，缓存命中也用普通输入单价，因此折算值是一个统一估计。混合组较全大节省约"+(100*saved).toFixed(1)+"个百分点的折算费用。正式调用都在用户确认的免费额度内。",["https://help.aliyun.com/zh/model-studio/model-pricing","submission/metrics.csv"]);

const failure = slide("从轨迹定位两个真实错误", "证据覆盖与事实修订都影响最后一份文档");
analysis.failures.forEach((f,i)=>{
  const x = i===0?66:662;
  text(failure,"Panel heading",f.title,x,194,548,75,21,{bold:true,color:c.teal});
  text(failure,"Observed error",f.observed,x,292,532,101,18);
  text(failure,"Propagation",f.propagation,x,426,532,142,18,{color:c.muted});
});
notes(failure,"失败复盘",
  analysis.failures.map((f,i)=>"第"+(i+1)+"例是"+f.title+"。"+f.observed+f.evidence+f.propagation+f.score).join(" ")
  +"这些轨迹让我们检查错误出现在取证、判断还是修订传播。对齐研究说明模型可能同意已有判断，但课程实验只能观察具体的行为，判断训练阶段原因还需要对照。",
  analysis.failures.map(f=>f.path));

const close = slide("适用范围与限制", "面向固定版本和指定配置的实验链路");
cell(close,"适用任务","代码入口和分支明确，可用静态证据或轻量探针复核",65,229,533);
cell(close,"实验边界","三个代码族，每例单次运行。验证覆盖配置与代码链路",655,229,530);
text(close,"Source","项目与轨迹地址  github.com/sp1kew1ck/scitrail-mas",70,526,1120,49,20,{color:c.teal,bold:true});
notes(close,"总结","这个系统给每一次科研实验留下可定位的证据，尤其适合存在配置覆盖和多条技术路径的仓库。我们的测试包含三个代码族，每个案例只跑一次，结果会受到模型和检索窗口影响。后续可以加入真实单批前向，把更多动态事实纳入验收。完整代码、逐步轨迹和评分命令可以在仓库找到。谢谢大家。");

const extra = slide("附录：成本与两项效果指标", "相同 12 例。横轴为每组云端等价费用");
await image(extra,path.join(dist,"cost-quality.png"),63,183,1154,439);
extra.speakerNotes.text = "问答页。原值见 submission/metrics.csv。";

for (const [i,s] of presentation.slides.items.entries()) {
  const png = await presentation.export({slide:s,format:"png",scale:0.6});
  await fs.writeFile(path.join(staging,"slide-"+(i+1)+".png"),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(staging,"candidate.pptx");
await (await PresentationFile.exportPptx(presentation)).save(candidate);
const config = process.env.SCITRAIL_PRESENTATION_SKILL;
if (config) {
  if (runtime) process.env.RUNTIME_NODE_MODULES ??= runtime;
  const { finalizePresentation } = await import(pathToFileURL(path.join(config,"container_tools/artifact_tool_utils.mjs")).href);
  await finalizePresentation({
    workspaceDir:root,candidatePath:candidate,finalPath:path.join(dist,"Scitrail-MAS.pptx"),
    pythonExecutable:process.env.SCITRAIL_PRESENTATION_PYTHON,
    integrityValidatorPath:path.join(config,"container_tools/inspect_presentation_package_integrity.py"),
    layoutValidatorPath:path.join(config,"container_tools/inspect_presentation_layout_geometry.py"),
    layoutArgs:["--expected-slide-size-emu","12192000,6858000"],
    explicitTotalSlideCount:8,fontPolicy:{basis:"design",families:[font]},
    verifyArtifactToolImport:true,receiptPath:path.join(staging,"validation-"+Date.now()+".json"),
  });
} else {
  await fs.copyFile(candidate,path.join(dist,"Scitrail-MAS.pptx"));
}
await fs.writeFile(path.join(dist,"rehearsal-script.json"),JSON.stringify(rehearsal,null,2)+"\n","utf8");
