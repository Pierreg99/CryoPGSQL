async function execute(path) {
  const output = document.getElementById("result");
  try {
    const response = await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sql:document.getElementById("sql").value})});
    output.textContent = JSON.stringify(await response.json(),null,2);
  } catch { output.textContent = "Local server unavailable"; }
}
document.getElementById("run").addEventListener("click",()=>execute("/query"));
document.getElementById("plan").addEventListener("click",()=>execute("/explain"));

async function refreshSchema() {
  const output = document.getElementById("schema");
  try {
    const response = await fetch("/schema");
    if (!response.ok) throw new Error("schema unavailable");
    const data = await response.json();
    output.textContent = data.tables.map(t => t.name + "\n" + t.definition).join("\n\n");
    if (data.truncated) output.textContent += "\nCatalog truncated";
  } catch { output.textContent = "Schema unavailable"; }
}
document.getElementById("schema-refresh").addEventListener("click",refreshSchema);
refreshSchema();

document.getElementById("build-query").addEventListener("click",()=>{
  const projection = document.getElementById("projection").value === "names" ? "name, status" : "*";
  const filter = document.getElementById("filter").value;
  const clause = filter === "active" ? " WHERE status = 'active'" : filter === "planned" ? " WHERE status = 'planned'" : "";
  document.getElementById("sql").value = "SELECT " + projection + " FROM projects" + clause + " ORDER BY id;";
});

async function refreshDiagram() {
  const panel=document.getElementById("diagram");
  panel.replaceChildren();
  try {
    const response=await fetch("/diagram");
    if (!response.ok) throw new Error("diagram unavailable");
    const data=await response.json();
    for (const node of data.nodes) {
      const card=document.createElement("article");
      const heading=document.createElement("h3");
      heading.textContent=node.name;
      card.append(heading);
      for (const col of node.columns) {
        const line=document.createElement("p");
        line.textContent=(col.pk?"PK · ":"")+col.name+" : "+col.type;
        card.append(line);
      }
      const up=document.createElement("button");
      up.textContent="Move up";
      up.setAttribute("aria-label","Move "+node.name+" up");
      up.addEventListener("click",()=>{
        const prev=card.previousElementSibling;
        if(prev && prev.tagName==="ARTICLE") panel.insertBefore(card,prev);
        up.focus();
      });
      const down=document.createElement("button");
      down.textContent="Move down";
      down.setAttribute("aria-label","Move "+node.name+" down");
      down.addEventListener("click",()=>{
        const next=card.nextElementSibling;
        if(next && next.tagName==="ARTICLE") panel.insertBefore(next,card);
        down.focus();
      });
      card.append(up,down);
      panel.append(card);
    }
    for (const edge of data.edges) {
      const line=document.createElement("p");
      line.textContent=edge.source+"."+edge.from+" → "+edge.target+"."+(edge.to||"(primary key)");
      panel.append(line);
    }
  } catch { panel.textContent="Diagram unavailable"; }
}
document.getElementById("diagram-refresh").addEventListener("click",refreshDiagram);
refreshDiagram();
