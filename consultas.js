// consultas.js
// ==========================================
// CONSULTAS PUNTO 5 — EarthquakeDB (versión visual)
// ==========================================

use("EarthquakeDB");

// Función auxiliar para mostrar estadísticas de forma visual
function ejecutarConsulta(titulo, descripcion, cursor) {
  print("======================================");
  print("CONSULTA: " + titulo);
  print("FILTRO:   " + descripcion);
  print("--------------------------------------");

  const res = cursor.explain("executionStats");
  const stats = res.executionStats;

  print("Documentos examinados (totalDocsExamined): " + stats.totalDocsExamined);
  print("Documentos devueltos   (nReturned):        " + stats.nReturned);
  print("Tiempo de ejecución     (ms):              " + stats.executionTimeMillis);

  // Si quieres ver el plan completo, descomenta esto:
  // print("Detalle executionStats:");
  // printjson(stats);

  print(); // línea en blanco final
}

// =========================================================
// a) Consulta por un terremoto específico
// =========================================================

// i. Filtrando por el año del evento mayor de 2015
ejecutarConsulta(
  "a.i - Terremotos con event_time > 2015-01-01",
  '{ event_time: { $gt: ISODate("2015-01-01T00:00:00Z") } }',
  db.earthquakes.find({
    event_time: { $gt: ISODate("2015-01-01T00:00:00Z") }
  })
);

// ii. Filtrando que el país donde ocurrió empiece por “Japa…”
ejecutarConsulta(
  "a.ii - Terremotos donde el país empieza por 'Japa'",
  '{ "location.country": { $regex: /^Japa/i } }',
  db.earthquakes.find({
    "location.country": { $regex: /^Japa/i }
  })
);

// =========================================================
// b) Consulta por un país concreto donde se han producido terremotos
// =========================================================

// i. Mostrar todos los terremotos con magnitud superior a 7.0
ejecutarConsulta(
  "b.i - Terremotos en Japón con magnitud > 7.0",
  '{ "location.country": "Japan", "parameters.mw": { $gt: 7.0 } }',
  db.earthquakes.find({
    "location.country": "Japan",
    "parameters.mw": { $gt: 7.0 }
  })
);

// ii. Incluir sólo los que presenten riesgo potencial de tsunami
ejecutarConsulta(
  "b.ii - Terremotos en Japón con magnitud > 7.0 y riesgo de tsunami",
  '{ "location.country": "Japan", "parameters.mw": { $gt: 7.0 }, "tsunami.potential": true }',
  db.earthquakes.find({
    "location.country": "Japan",
    "parameters.mw": { $gt: 7.0 },
    "tsunami.potential": true
  })
);
