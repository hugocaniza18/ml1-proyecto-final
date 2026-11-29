'use client';
import {useState} from 'react';
import data from './portal-data.json';

const links=[['inicio','Inicio'],['metodologia','Metodología'],['exploracion','Exploración'],['resultados','Resultados'],['conclusiones','Conclusiones'],['recursos','Recursos']];
const fmt = (n: number | null) => n === null ? '—' : n.toLocaleString('es', {minimumFractionDigits: 4, maximumFractionDigits: 4});
function modelName(id: string) {
  if (id.startsWith('mayoria')) return 'Mayoría';
  if (id.startsWith('siempre_positivo')) return 'Siempre positivo';
  if (id.startsWith('persistencia')) return 'Persistencia';
  return id.startsWith('LR') ? 'Regresión logística' : 'Random Forest';
}
type Model=typeof data.models[number];
function Heading({index,title,children}:{index:string,title:string,children:React.ReactNode}){return <div className="section-heading"><span className="eyebrow">{index}</span><h2>{title}</h2><p>{children}</p></div>}
function Timeline({h}:{h:0|7}){return <article className="card timeline"><div className="timeline-title"><span className="tag">h{h}</span><h3>Estado registrado en {h===0?'t':'t+7'}</h3></div><div className="time-track"><div className="weather-window"><small>Clima anterior</small><strong>7 o 14 días</strong><small>t−7 / t−14 → t−1</small></div><span aria-hidden="true">→</span><div className={'time-point '+(h===0?'target':'')}><b>t</b><small>{h===0?'Etiqueta':'Referencia'}</small></div>{h===7&&<><span aria-hidden="true">→</span><div className="time-point target"><b>t+7</b><small>Etiqueta</small></div></>}</div><p>{h===0?'Clasificamos el estado registrado en la fecha de referencia.':'Exigimos una observación evaluada exactamente siete días después. Incluye positivos previos; no identifica exclusivamente nuevas infecciones.'}</p></article>}
function Classes(){return <svg viewBox="0 0 430 225" role="img" aria-label="Desarrollo: h0, 188 negativos y 171 positivos; h7, 157 negativos y 156 positivos.">{[0,100,200].map(n=><g key={n}><line x1="50" x2="410" y1={175-n*.65} y2={175-n*.65}/><text x="40" y={179-n*.65} textAnchor="end">{n}</text></g>)}{data.classes.map((c,i)=><g key={c.horizon}>{[c.negative,c.positive].map((n,j)=><g key={j}><rect x={95+i*180+j*54} y={175-n*.65} width="38" height={n*.65} rx="4" fill={j===0?'#287063':'#b86449'}/><text x={114+i*180+j*54} y={167-n*.65} textAnchor="middle">{n}</text></g>)}<text x={141+i*180} y="204" textAnchor="middle">h{c.horizon} · n={c.negative+c.positive}</text></g>)}</svg>}
function Correlations(){const labels=['HR','T','Lluvia','Vel.','u','v'];return <><svg viewBox="0 0 420 300" role="img" aria-label="Pearson: desarrollo h0, ventana de 14 días. Cada celda muestra el valor de correlación.">{labels.map((l,i)=><g key={l}><text x={103+i*45} y="24" textAnchor="middle">{l}</text><text x="73" y={60+i*41} textAnchor="end">{l}</text></g>)}{data.correlations.map((row,i)=>row.map((v,j)=>{const a=Math.abs(v),rgb=v>=0?[242-207*a,247-135*a,244-145*a]:[242-186*a,247-137*a,244-95*a];return <g key={`${i}-${j}`}><rect x={81+j*45} y={34+i*41} width="43" height="39" rx="3" fill={`rgb(${rgb.join(',')})`}/><text x={102+j*45} y={58+i*41} textAnchor="middle" style={{fill:a>.6?'white':'#18382e'}}>{v.toFixed(2).replace('.',',')}</text></g>}))}</svg><p className="small">HR y T: medias · Lluvia: acumulada · Vel.: velocidad media · u/v: componentes medias del viento. Verde: correlación positiva; azul: negativa.</p></>}
function Coverage(){return <svg viewBox="0 0 940 260" role="img" aria-label="Cobertura mensual de desarrollo h0: 359 muestras. No hay registros entre febrero y julio de 2025; no implica ausencia de roya.">{[0,20,40,60].map(n=><g key={n}><line x1="42" x2="920" y1={185-n*2.3} y2={185-n*2.3}/><text x="30" y={189-n*2.3} textAnchor="end">{n}</text></g>)}{data.coverage.map((c,i)=><g key={c.month}><title>{`${c.month}: ${c.negative===null?'sin registros':`${c.negative} negativos, ${c.positive} positivos`}`}</title>{c.negative===null?<rect x={55+i*54} y="50" width="35" height="135" fill="#e5e9e2" rx="3"/>:<><rect x={55+i*54} y={185-c.negative*2.3} width="35" height={c.negative*2.3} fill="#287063"/><rect x={55+i*54} y={185-(c.negative+(c.positive??0))*2.3} width="35" height={(c.positive??0)*2.3} fill="#b86449"/></>}<text transform={`translate(${75+i*54},207) rotate(-40)`} textAnchor="end">{c.month}</text></g>)}</svg>}
function Legend({missing=false}:{missing?:boolean}){return <div className="legend"><span className="negative">Negativo</span><span className="positive">Positivo</span>{missing&&<span className="missing">Sin registros</span>}</div>}
function Matrix({model}:{model:Model}){return <figure className="card"><figcaption><h3>{modelName(model.id)}</h3><p className="small">{model.window?`${model.window} días · modelo final E7`:'Referencia sencilla'}</p></figcaption><table className="matrix"><caption>Clase real en filas; clase predicha en columnas.</caption><thead><tr><th scope="col">Real ↓ / Predicha →</th><th scope="col">Negativo</th><th scope="col">Positivo</th></tr></thead><tbody>{model.matrix.map((row,i)=><tr key={i}><th scope="row">{i===0?'Negativo':'Positivo'}</th>{row.map((n,j)=><td key={j} className={i===j?'correct':'incorrect'}>{n}</td>)}</tr>)}</tbody></table></figure>}

const recursos = [
  ['informe-academico.zip', 'Informe académico', 'Metodología, resultados y bibliografía.'],
  ['01_datos_y_exploracion.ipynb', '01 · Datos y exploración', 'Fuentes, etiquetas, exclusiones, particiones y EDA.'],
  ['02_feature_engineering.ipynb', '02 · Feature engineering', 'Construcción y control de las familias E3 y E4.'],
  ['03_modelado_y_evaluacion.ipynb', '03 · Modelado y evaluación', 'Recorrido E0–E7, diagnósticos de E6 y evaluación final con referencias.'],
];

function Resultados({h, setH}: {h: 0 | 7; setH: (value: 0 | 7) => void}) {
  const modelos = data.models.filter(modelo => modelo.horizon === h);
  const final = modelos.find(modelo => modelo.selected)!;
  const referencia = modelos.find(modelo => modelo.id === (h === 7 ? 'persistencia_h7' : 'siempre_positivo_h0'))!;
  const parametros = final.parameters!;
  const metricas = [
    ['F1', final.f1], ['F2', final.f2], ['Precisión', final.precision],
    ['Recall', final.recall], ['Especificidad', final.specificity],
    ['Balanced accuracy', final.balancedAccuracy], ['ROC AUC', final.rocAuc], ['AP', final.averagePrecision],
  ] as const;

  return <section id="resultados" className="section soft">
    <div className="wrap">
      <Heading index="Resultados E7" title="Dos modelos elegidos por validación temporal">
        La selección maximizó F2 con recall medio ≥ 0,80 y especificidad media ≥ 0,30.
      </Heading>
      <div className="toolbar">
        <div className="horizon-switch" role="group" aria-label="Horizonte de evaluación">
          {([0, 7] as const).map(value => <button key={value} aria-pressed={h === value} onClick={() => setH(value)}>
            h{value}<span>{value === 0 ? 'Estado en t' : 'Estado en t+7'}</span>
          </button>)}
        </div>
        <p className="small">{final.n} muestras históricas</p>
      </div>
      <div className="selection-label" aria-live="polite">
        <h3>{modelName(final.id)} {final.family} · {final.window} días</h3>
        <p>{final.features} predictores · Umbral {final.threshold?.toLocaleString('es')} · {'model__C' in parametros
          ? `C = ${parametros.model__C}`
          : `Profundidad máxima ${parametros.model__max_depth} · Mínimo ${parametros.model__min_samples_leaf} por hoja`}</p>
        <p>Validación media · F1 {fmt(final.cvF1)} · F2 {fmt(final.cvF2)} · Recall {fmt(final.cvRecall)} · Especificidad {fmt(final.cvSpecificity)}</p>
      </div>
      <h3 className="subheading">Evaluación histórica</h3>
      <div className="metrics-grid">
        {metricas.map(([label, value]) => <div className="metric" key={label}><span>{label}</span><strong>{fmt(value)}</strong></div>)}
      </div>
      <div className="two-grid">
        <Matrix model={final}/>
        <Matrix model={referencia}/>
      </div>
      <div className="card">
        <h3>Comparación histórica con E0 y las referencias</h3>
        <div className="table-scroll" tabIndex={0} role="region" aria-label="Comparación histórica">
          <table className="model-table">
            <thead><tr><th scope="col">Modelo</th><th scope="col">F1</th><th scope="col">F2</th><th scope="col">Recall</th><th scope="col">Especificidad</th><th scope="col">FN</th></tr></thead>
            <tbody>{[final, ...modelos.filter(modelo => !modelo.selected)].map(modelo =>
              <tr key={`${modelo.stage}-${modelo.id}`} className={modelo.selected ? 'selected-row' : undefined}>
                <th scope="row">{modelName(modelo.id)}{modelo.stage === 'Baseline' ? '' : ` · ${modelo.stage}`}</th>
                <td>{fmt(modelo.f1)}</td><td>{fmt(modelo.f2)}</td><td>{fmt(modelo.recall)}</td>
                <td>{fmt(modelo.specificity)}</td><td>{modelo.matrix[1][0]}</td>
              </tr>
            )}</tbody>
          </table>
        </div>
      </div>
      <aside className="callout">
        <h3>{h === 7 ? 'Persistencia detectó 18 de 24 positivos' : 'Siempre positivo detectó los 37 positivos'}</h3>
        <p>{h === 7
          ? 'E7 detectó 11. Persistencia usa el estado registrado en t, cuya disponibilidad operativa también es incierta.'
          : 'E7 detectó 25. La regla siempre positiva clasifica como positivos los 29 casos negativos.'}</p>
      </aside>
    </div>
  </section>;
}

export default function Home() {
  const [h, setH] = useState<0 | 7>(7);
  const [menu, setMenu] = useState(false);

  return <>
    <a className="skip-link" href="#contenido">Saltar al contenido</a>
    <header><div className="nav-wrap">
      <a className="brand" href="#inicio" onClick={() => setMenu(false)}>Roya<span> &amp; clima</span><small>ML1 · FIUNA</small></a>
      <button className="menu-button" aria-controls="navigation" aria-expanded={menu} onClick={() => setMenu(!menu)}>Menú {menu ? '−' : '+'}</button>
      <nav id="navigation" className={menu ? 'open' : ''} aria-label="Navegación principal" onKeyDown={event => {if (event.key === 'Escape') setMenu(false);}}>
        {links.map(([id, label]) => <a key={id} href={`#${id}`} onClick={() => setMenu(false)}>{label}</a>)}
      </nav>
    </div></header>
    <main id="contenido">
      <section id="inicio" className="hero wrap">
        <div><span className="eyebrow">Machine Learning 1 · FIUNA · 2026</span>
          <h1>¿Qué nos dice el clima sobre la roya de soja?</h1>
          <p className="lead">Evaluamos si la meteorología anterior permite distinguir el estado registrado de roya, en la fecha de referencia y siete días después.</p>
          <div className="actions"><a className="button primary" href="#resultados">Ver resultados E7</a><a className="button" href="/academico/informe-academico.zip" download>Descargar informe</a></div>
          <p className="scope-note">Estudio retrospectivo con alcance académico.</p>
        </div>
        <aside className="card hero-summary"><h2>Modelos finales</h2><dl>
          {data.models.filter(modelo => modelo.selected).map(modelo =>
            <div key={modelo.horizon}><dt>h{modelo.horizon}</dt><dd>{modelName(modelo.id)} · {modelo.features} predictores · {modelo.window} días</dd></div>
          )}
        </dl></aside>
      </section>
      <section id="metodologia" className="section soft"><div className="wrap">
        <Heading index="Metodología" title="Ventanas meteorológicas antes de la referencia">Se compararon ventanas de 7 y 14 días, ambas hasta t−1.</Heading>
        <div className="two-grid"><Timeline h={0}/><Timeline h={7}/></div>
        <div className="method-strip">
          <div><strong>Predictores</strong><p>A las variables base se agregaron favorabilidad, punto de rocío, variabilidad y tendencias.</p></div>
          <div><strong>Validación temporal</strong><p>Tres bloques con entrenamiento creciente y purga de 14 días.</p></div>
          <div><strong>Evaluación histórica</strong><p>Enero–marzo de 2026, campaña previamente observada.</p></div>
        </div>
      </div></section>
      <section id="exploracion" className="section wrap">
        <Heading index="Exploración" title="Cobertura y clases en desarrollo">359 muestras h0 y 313 h7. Se excluyen la purga y la evaluación histórica.</Heading>
        <div className="two-grid">
          <figure className="card chart-card"><figcaption><h3>Balance por horizonte</h3></figcaption><Classes/><Legend/></figure>
          <figure className="card chart-card"><figcaption><h3>Correlación de variables base</h3><p className="small">h0 · desarrollo · ventana de 14 días</p></figcaption><Correlations/></figure>
        </div>
        <figure className="card chart-card coverage">
          <figcaption><h3>Cobertura mensual de h0</h3></figcaption>
          <div className="coverage-scroll" role="region" aria-label="Cobertura mensual, desplazable horizontalmente" tabIndex={0}><Coverage/></div>
          <Legend missing/>
        </figure>
      </section>
      <Resultados h={h} setH={setH}/>
      <section id="conclusiones" className="section wrap">
        <Heading index="Conclusiones" title="La mejora histórica tiene límites">E7 reduce los falsos negativos frente a E0 en ambos horizontes. La evidencia sigue siendo retrospectiva.</Heading>
        <div className="conclusion-grid">
          <article><h3>Campaña y ubicación</h3><p>El histórico es pequeño, ya se había observado y contiene ubicaciones repetidas.</p></article>
          <article><h3>Etiquetas y meteorología</h3><p>Las fechas de muestreo y disponibilidad de la etiqueta conservan incertidumbre. ERA5 es retrospectivo y la humedad relativa aproxima el mojado foliar.</p></article>
          <article><h3>Validación pendiente</h3><p>La búsqueda y la selección reutilizaron los mismos folds. La utilidad como alerta requiere una evaluación independiente.</p></article>
        </div>
      </section>
      <section id="recursos" className="section soft"><div className="wrap">
        <Heading index="Recursos" title="Informe y notebooks">La reproducción completa requiere acceso a los insumos autorizados del proyecto.</Heading>
        <div className="resource-grid">{recursos.map(([file, title, desc]) =>
          <a className="resource-card" key={file} href={`/academico/${file}`} download><h3>{title} ↓</h3><p>{desc}</p></a>
        )}</div>
        <div className="resource-links">
          <a href="/academico/INFORME.md" download>Informe en Markdown</a>
          <a href="https://github.com/hugocaniza18/ml1-proyecto-final" target="_blank" rel="noreferrer">Repositorio ↗</a>
        </div>
        <p className="small source-note">Fuentes: <a href="https://ciram.epagri.sc.gov.br/agroconnect/">Epagri/CIRAM</a> · <a href="https://open-meteo.com/en/docs/historical-weather-api">Open-Meteo / ERA5</a> (meteorología, CC BY 4.0).</p>
      </div></section>
    </main>
    <footer className="wrap">
      <div><strong>Roya &amp; clima</strong><p>Ingeniería Electrónica · FIUNA · Universidad Nacional de Asunción<br/>Machine Learning 1 (23433) · 2026</p></div>
      <div><a href="https://github.com/hugocaniza18">Hugo Rene Caniza Portillo</a><small>hcaniza@fiuna.edu.py</small><a href="https://github.com/Rub3nL0pez">Ruben Dario Lopez Sanabria</a><small>rubenlopez@fiuna.edu.py</small></div>
    </footer>
  </>;
}
