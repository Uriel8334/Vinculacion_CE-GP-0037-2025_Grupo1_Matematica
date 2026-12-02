"""Comprueba la lógica de conjuntos y los puntos utilizados en sus diagramas.

Requiere Python y Node.js. Ejecutar desde cualquier directorio.
"""
from pathlib import Path
import subprocess

html = Path(__file__).resolve().parents[1] / "simuladores/simulador_1_2_conjuntos_venn.html"
script = html.read_text(encoding="utf-8").split("<script>", 1)[1].split("</script>", 1)[0]
checks = """
const assert = require("node:assert/strict");
assert.equal(laws.length,23);
for (const [family,title,left,right] of laws) {
  if (title.startsWith("¿")) continue;
  for (let r=0;r<8;r++) assert.equal(evaluate(left,r),evaluate(right,r),title+" / región "+r);
}
const expectedMasks = {
  union:[1,2,3], intersection:[3], difference:[1], reverse:[2],
  complementA:[0,2], complementB:[0,1]
};
for (const [name,masks] of Object.entries(expectedMasks)) {
  assert.deepEqual([0,1,2,3].filter(r=>evaluate(expressions[name],r)),masks);
}
for (const {circles,points} of Object.values(geometry)) {
  points.forEach(([x,y],mask)=>{
    const hit = circles.reduce((r,[cx,cy,radius],i)=>r|((x-cx)**2+(y-cy)**2<=radius**2 ? 1<<i : 0),0);
    assert.equal(hit,mask,"Centro de la región "+mask);
  });
}
const toMask = (values) => values.reduce((n,x)=>n | (1<<(x-1)),0);
const [a,b] = groups.map(s=>toMask([...s]));
const u = toMask(universe);
const formulas = {union:a|b,intersection:a&b,difference:a&~b,reverse:b&~a,complementA:u&~a,complementB:u&~b};
for (const [name,bits] of Object.entries(formulas)) {
  assert.equal(toMask(valuesOf(r=>evaluate(expressions[name],r),groups,activeU)),bits,name);
}
const equalSets = [new Set([2,4]),new Set([2,4])];
assert.deepEqual(valuesOf(r=>evaluate(expressions.difference,r),equalSets,universe),[]);
assert.deepEqual(valuesOf(r=>evaluate(expressions.reverse,r),equalSets,universe),[]);
assert.deepEqual(valuesOf(r=>evaluate(expressions.union,r),equalSets,new Set()),[]);
const regions = new Set(universe.map(x=>signature(x,groups)));
assert.equal(regions.size,8,"El ejemplo de tres conjuntos muestra las ocho regiones");
console.log("OK: 22 identidades por regiones, contraste de diferencias, 6 operaciones, universo vacío y 15 puntos de Venn.");
"""
subprocess.run(["node", "-"], input=(script + checks).encode("utf-8"), check=True)
