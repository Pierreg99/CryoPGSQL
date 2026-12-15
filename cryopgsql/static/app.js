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
