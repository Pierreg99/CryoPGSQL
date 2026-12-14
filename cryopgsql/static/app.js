async function execute(path) {
  const output = document.getElementById("result");
  try {
    const response = await fetch(path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({sql:document.getElementById("sql").value})});
    output.textContent = JSON.stringify(await response.json(),null,2);
  } catch { output.textContent = "Local server unavailable"; }
}
document.getElementById("run").addEventListener("click",()=>execute("/query"));
document.getElementById("plan").addEventListener("click",()=>execute("/explain"));
