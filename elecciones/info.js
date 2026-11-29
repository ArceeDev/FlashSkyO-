/* Datos documentales de la web (sondeos y programas). Cada dato cita su fuente; lo que no está contrastado se marca. */

/* ---- SONDEOS ----
   Fuente de la tabla: Wikipedia, "Opinion polling for the 2026 Spanish general election" (leída el 29-N-2026).
   Estimación de voto en %. `esc` = escaños (punto medio si la encuesta da un rango); null = la encuesta no los da.
   Criterio de inclusión: encuestadora independiente (no encargada por un partido), una sola encuesta por encuestadora (la más reciente),
   trabajo de campo terminado el 20-N o después y con una duración máxima de 30 días. */
window.SONDEOS = {
  fuente: "https://en.wikipedia.org/wiki/Opinion_polling_for_the_2026_Spanish_general_election",
  incluidas: [
    { quien: "GESOP / The Adelaide Review", campo: "25–27 nov", n: 900,   v: { PP: 32.1, PSOE: 27.8, VOX: 16.6, FA: 8.7 }, esc: { PP: 133,   PSOE: 109.5, VOX: 54.5, FA: 16 } },
    { quien: "Data10 / OKDiario",           campo: "23 nov",    n: 1500,  v: { PP: 31.8, PSOE: 28.3, VOX: 18.4, FA: 6.3 }, esc: { PP: 131,   PSOE: 117,   VOX: 62,   FA: 8 } },
    { quien: "AtlasIntel / PollsterGraph",  campo: "20–23 nov", n: 1045,  v: { PP: 29.1, PSOE: 29.8, VOX: 17.8, FA: 7.4 }, esc: { PP: 121,   PSOE: 120,   VOX: 64,   FA: 13 } },
    { quien: "Sigma Dos / El Mundo",        campo: "16–23 nov", n: 5252,  v: { PP: 31.9, PSOE: 28.6, VOX: 17.8, FA: 5.5 }, esc: { PP: 127,   PSOE: 117,   VOX: 60.5, FA: 9 } },
    { quien: "EM-Analytics / Electomanía",  campo: "9–23 nov",  n: 9456,  v: { PP: 31.5, PSOE: 28.9, VOX: 17.9, FA: 5.9 }, esc: { PP: 130,   PSOE: 122,   VOX: 55,   FA: 9 } },
    { quien: "SW Demoscopia / La Séptima",  campo: "26 oct–23 nov", n: 13000, v: { PP: 30.3, PSOE: 32.9, VOX: 15.3, FA: 6.8 }, esc: { PP: 126, PSOE: 135, VOX: 48.5, FA: 10 } }
  ],
  excluidas: [
    "Tres sondeos de la lista de Wikipedia figuran con «PSOE» como promotor (26–28 nov). Son datos del propio partido y no entran en la media.",
    "Cinco encuestas de GESOP y otra de Data10 que se solapan en el tiempo con las incluidas. Solo cuenta la más reciente de cada encuestadora para no repetir la misma muestra.",
    "SocioMétrica / El Español (trabajo de campo desde el 1 de septiembre): ventana demasiado larga para ser una foto de noviembre."
  ],
  media_prensa: { quien: "El Periódico (Prensa Ibérica), 29-N", v: { PP: 30.7, PSOE: 29.1, VOX: 18.0, FA: 6.1 }, url: "https://www.elcorreogallego.es/espana/2026/11/29/sondeos-elecciones-generales-noviembre-2026-encuestas-136983432.html", nota: "Promedio de todas las encuestas de 2026; el medio no detalla qué encuestas incluye." },
  res2023: { quien: "Elecciones del 23-J-2023 (Ministerio del Interior)", v: { PP: 33.1, PSOE: 31.7, VOX: 12.4, FA: 12.3 }, esc: { PP: 137, PSOE: 121, VOX: 33, FA: 31 }, nota: "En 2023 Frente Amplio concurrió como Sumar." }
};

/* ---- PROGRAMAS ----
   `c`: nº de fuentes que lo recogen de las tres consultadas. 2+ = contrastada; 1 = una sola fuente (no confirmada).
   Fuentes: [1] El Diario de Madrid (25-nov), [2] El Plural (26-nov), [3] DatosClaros (comparador). No se han leído los programas oficiales. */
window.PROG_FUENTES = [
  { n: 1, t: "El Diario de Madrid, 25-nov-2026", u: "https://www.eldiariodemadrid.es/politica/programas-electorales-29n-comparativa-psoe-pp-vox-frente-amplio-sergio-escorial-martin/20261125145131147960.html" },
  { n: 2, t: "El Plural, 26-nov-2026", u: "https://www.elplural.com/politica/espana/propone-cada-partido-elecciones-29n-diferencias-entre-programas-psoe-pp-vox-frente-amplio-podemos_805180102" },
  { n: 3, t: "DatosClaros, comparador 29N", u: "https://www.datosclaros.es/comparador-de-programas-29n/" }
];

window.PROGRAMAS = {
  PSOE: { nota: "Fuente [3] atribuye varias medidas a decretos o resoluciones, no al programa. Jornada: 37,5 h y luego 35 h [2], frente a 36 h en 2030 en la resolución de 2024 [3].", items: [
    ["Vivienda", "Mantener la intervención pública en el alquiler.", 2],
    ["Vivienda", "1 % del PIB al año en vivienda y un parque público estatal de 100.000 viviendas.", 1],
    ["Impuestos", "Más tributación para los grandes patrimonios y las rentas altas.", 2],
    ["Impuestos", "Tipo del 35 % a determinadas ganancias de más de 300.000 €.", 1],
    ["Empleo", "Completar las 37,5 horas sin bajar el salario y avanzar hacia las 35 por negociación colectiva.", 1],
    ["Pensiones", "Un año más de cotización por cada hijo.", 1],
    ["Sanidad", "Reducir listas de espera y reforzar atención primaria y salud mental.", 1],
    ["Energía", "Mantener el calendario de cierre nuclear y apostar por renovables.", 2],
    ["Familia", "«Cuenta de Futuro» de 1.000 € por recién nacido.", 1]
  ]},
  PP: { nota: "Fuente [2] dice «derogar» y «modificar» la Ley Trans en el mismo texto. Fuente [3] indica que la «renta de activación» anunciada no figura en el documento.", items: [
    ["Vivienda", "Derogar la Ley de Vivienda y eliminar las zonas tensionadas.", 3],
    ["Vivienda", "Construir un millón de viviendas con una nueva Ley del Suelo.", 1],
    ["Vivienda", "IVA de la primera vivienda del 10 % al 4 % para menores de 40 años.", 1],
    ["Impuestos", "Rebajas fiscales para trabajadores, familias y autónomos.", 2],
    ["Inmigración", "Endurecer los requisitos de entrada y permanencia y reforzar las expulsiones.", 2],
    ["Energía", "Prolongar la vida de las centrales nucleares.", 2],
    ["Pensiones", "Revalorización anual con el IPC.", 1],
    ["Sanidad", "Reforzar la atención primaria y contratar más profesionales.", 1],
    ["Educación", "Libertad de elección de centro y una prueba de acceso a la universidad común.", 1]
  ]},
  VOX: { nota: "[2] afirma que el programa no concreta los tipos de los grandes impuestos; [3] da cifras de un documento económico de octubre de 2025. No se ha podido verificar cuál es el documento vigente.", items: [
    ["Vivienda", "Derogar la Ley de Vivienda.", 3],
    ["Vivienda", "Prioridad nacional en el acceso a la vivienda protegida.", 2],
    ["Vivienda", "IVA a cero en la primera vivienda nueva y bonificación del 100 % del ITP en la usada.", 1],
    ["Impuestos", "Rebajar IRPF, IVA e Impuesto de Sociedades.", 2],
    ["Impuestos", "Sociedades del 25 % al 15 % y supresión de patrimonio, sucesiones y donaciones (según el documento de 2025).", 1],
    ["Empleo", "Cuota cero para autónomos con ingresos por debajo del SMI.", 2],
    ["Educación", "Educación infantil gratuita de 0 a 3 años.", 2],
    ["Inmigración", "Prioridad nacional y expulsión de irregulares y de extranjeros con delitos graves.", 2],
    ["Energía", "Prolongar las nucleares y revertir el Pacto Verde y las zonas de bajas emisiones.", 2]
  ]},
  FA: { nota: "[3] cita una proposición de Sumar de herencias a partir de 1 millón, frente a los 10 millones que recoge [2]. [3] dice «sin propuesta localizada» en pensiones e inmigración.", items: [
    ["Vivienda", "1 % del PIB anual en vivienda.", 2],
    ["Vivienda", "1,5 millones de viviendas públicas en doce años y limitación de alquileres en zonas tensionadas.", 1],
    ["Impuestos", "Tipo mínimo efectivo del 20 % en Sociedades para grandes empresas.", 1],
    ["Impuestos", "Impuesto anual del 3 % a patrimonios de más de 50 millones.", 1],
    ["Empleo", "Jornada de 37,5 a 32 horas sin pérdida salarial.", 1],
    ["Sanidad", "Gestión pública directa de la sanidad.", 2],
    ["Familia", "Ayuda universal de 200 € al mes por menor de 18 años.", 1],
    ["Energía", "Mantener el calendario nuclear.", 2],
    ["Programa", "908 propuestas en 151 páginas; coincide con el PSOE en 22 de los 23 asuntos en que ambos se pronuncian.", 1]
  ]},
  PODEMOS: { nota: "Fuentes en conflicto: [1] decía el 25-nov que Podemos no tenía programa completo; [2] analiza uno el día 26. En alquiler, [2] dice -40 % y [3] no da porcentaje. En jornada, [2] da 30 h y [3] 35 h.", items: [
    ["Vivienda", "Bajar por ley el precio del alquiler (un 40 % según [2]).", 2],
    ["Empleo", "Salario mínimo de 1.800 € al mes.", 2],
    ["Empleo", "Jornada de 30 horas semanales (35 según [3]).", 2],
    ["Pensiones", "Jubilación ordinaria a los 63 años y pensión mínima igual al SMI.", 1],
    ["Energía", "Nacionalizar Repsol y crear una empresa pública de energía.", 1],
    ["Exterior", "Salir de la OTAN y cerrar las bases de Rota y Morón.", 1],
    ["Impuestos", "Tipo mínimo del 19 % en Sociedades y reparto público de beneficios extraordinarios de la banca.", 1]
  ]},
  ERC: { nota: "Solo aparece en [3], que mezcla programa, proposiciones de ley y declaraciones.", items: [
    ["Vivienda", "1,5 % del PIB en vivienda y traspaso de la SAREB y de Casa 47 a Cataluña.", 1],
    ["Impuestos", "Tramo de grandes fortunas desde 100 millones y IRPF del 35 % a ganancias de capital altas.", 1],
    ["Empleo", "SMI al 60 % del salario medio y un SMI catalán de 1.460 €.", 1],
    ["Inmigración", "Competencias de migración y asilo para Cataluña.", 1]
  ]},
  JUNTS: { nota: "Solo aparece en [3].", items: [
    ["Vivienda", "Deducción del 15 % del alquiler o la hipoteca, hasta 11.630 € al año.", 1],
    ["Impuestos", "Exención de IVA para autónomos y pymes con facturación inferior a 85.000 €.", 1],
    ["Inmigración", "Competencias de inmigración para Cataluña por ley orgánica.", 1]
  ]},
  BILDU: { nota: "Solo aparece en [3].", items: [
    ["Vivienda", "Recargo del 20 % en el IRPF foral a la vivienda turística y a alquileres por encima del índice.", 1],
    ["Impuestos", "Suprimir la bonificación del 90 % en Sociedades a entidades con más de cinco viviendas en alquiler.", 1]
  ]},
  PNV: { nota: "Solo aparece en [3]; sin datos de vivienda ni impuestos.", items: [
    ["Pensiones", "Transferir a Euskadi la gestión del régimen económico de la Seguridad Social.", 1],
    ["Empleo", "Un salario mínimo propio para Euskadi, superior al estatal.", 1]
  ]},
  BNG: { nota: "Solo aparece en [3].", items: [
    ["Vivienda", "Topar los alquileres por ley y suspender los desahucios sin alternativa.", 1],
    ["Empleo", "SMI al 60 % del salario medio y jornada de 32 horas en cuatro días.", 1],
    ["Sanidad", "Sanidad exclusivamente pública.", 1]
  ]},
  SALF: { nota: "Solo aparece en [3], que cita a Canal 4 Diario para vivienda.", items: [
    ["Vivienda", "Reducir un 35 % el coste de la primera vivienda y avales del 20 % para menores de 40 años.", 1],
    ["Impuestos", "Eliminar el IBI y la cuota de autónomos.", 1],
    ["Sanidad", "Plazos máximos: 60 días para operar, 30 para el especialista, 7 para pruebas prioritarias.", 1]
  ]}
};
