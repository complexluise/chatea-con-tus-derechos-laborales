# Información Legal y Disclaimers

## ⚠️ Aviso Legal Importante

**Este proyecto NO constituye asesoría legal profesional.** Es una herramienta educativa e informativa diseñada para facilitar el acceso a información contenida en el Código Sustantivo del Trabajo de Colombia.

---

## 📜 Sobre el Código Sustantivo del Trabajo (CST)

### Fuente de Datos

Los datos utilizados en este proyecto provienen del **Código Sustantivo del Trabajo de Colombia**, legislación oficial de la República de Colombia que regula las relaciones laborales.

**Fuente Oficial:** Ministerio del Trabajo de Colombia
- Sitio web: [https://www.mintrabajo.gov.co/](https://www.mintrabajo.gov.co/)
- Normativa: Decreto 2663 de 1950 y sus modificaciones

### Última Actualización

El dataset de este proyecto fue creado y actualizado en: **Enero 2026**

**Nota:** La legislación laboral puede cambiar. Este proyecto puede no reflejar las reformas más recientes. Para información oficial y actualizada, consulte siempre las fuentes gubernamentales.

---

## 🤖 Limitaciones del Sistema

### Tecnología RAG (Retrieval-Augmented Generation)

Este proyecto utiliza un sistema RAG basado en:
- **Recuperación de información:** BM25 + búsqueda vectorial (FAISS)
- **Generación de respuestas:** Modelos de lenguaje (LLM) de Google Gemini
- **Embeddings:** Jina Embeddings v3

### Limitaciones Conocidas

1. **No es infalible:** El sistema puede cometer errores, omitir información relevante, o malinterpretar consultas complejas.

2. **Depende de la calidad del LLM:** Las respuestas son generadas por un modelo de IA que, aunque avanzado, puede:
   - Generar información incorrecta ocasionalmente
   - No capturar matices legales complejos
   - Dar respuestas incompletas

3. **Contexto limitado:** El sistema solo tiene acceso al texto del CST. No considera:
   - Jurisprudencia (sentencias judiciales)
   - Decretos reglamentarios específicos
   - Convenciones colectivas
   - Legislación complementaria
   - Contexto específico de cada caso

4. **No personalizado:** Las respuestas son generales. Cada situación laboral es única y requiere análisis específico.

5. **Evaluación continua:** Según nuestras evaluaciones (ver `evals/EVALUATION_REPORT.md`):
   - Fidelidad al contexto: 96.35% (muy bueno)
   - Relevancia de respuestas: 81.55% (aceptable, mejorable)
   - Algunas métricas aún requieren optimización

---

## 🚫 Este Sistema NO Debe Usarse Para:

- ❌ Tomar decisiones legales definitivas
- ❌ Representación legal ante autoridades
- ❌ Sustituir consulta con un abogado laboralista
- ❌ Casos que involucren conflictos legales activos
- ❌ Situaciones que requieran interpretación legal especializada

---

## ✅ Este Sistema ES Útil Para:

- ✅ Educación sobre derechos laborales básicos
- ✅ Consulta rápida de artículos del CST
- ✅ Orientación inicial sobre temas laborales
- ✅ Identificar qué artículos podrían aplicar a tu situación
- ✅ Preparación para consulta con profesional legal

---

## 🏛️ Cuándo Buscar Asesoría Legal Profesional

**Debes consultar con un abogado laboralista si:**

- Fuiste despedido y consideras que fue injusto
- Tu empleador no ha pagado salarios, prestaciones o liquidación
- Sufres acoso laboral o discriminación
- Tienes un accidente de trabajo
- Vas a firmar un contrato importante o finiquito
- Tienes conflicto con tu empleador que no se resuelve
- Necesitas demandar o defenderte en un proceso laboral
- Cualquier situación legal compleja o de alto impacto

### Recursos para Encontrar Ayuda Legal en Colombia

**Inspecciones de Trabajo (Gratuito):**
- Ministerio del Trabajo: [https://www.mintrabajo.gov.co/](https://www.mintrabajo.gov.co/)
- Línea gratuita: 018000 11 20 19
- Encuentra tu inspección regional en el sitio web del MinTrabajo

**Consultorios Jurídicos Universitarios (Gratuito):**
- Ofrecidos por universidades con facultad de derecho
- Atienden casos de personas de bajos recursos
- Busca "consultorio jurídico gratuito + [tu ciudad]"

**Defensoría del Pueblo (Gratuito):**
- Para vulneración de derechos fundamentales
- [https://www.defensoria.gov.co/](https://www.defensoria.gov.co/)

**Abogados Laboralistas Privados:**
- Para casos complejos o urgentes
- Muchos ofrecen primera consulta gratuita
- Busca colegios de abogados en tu ciudad para referencias

---

## 📞 Denuncias de Violaciones Laborales

Si tus derechos laborales están siendo violados:

**Línea Nacional del Ministerio del Trabajo:**
- 📞 018000 11 20 19 (gratuita nacional)
- 📧 atencionalciudadano@mintrabajo.gov.co

**Inspecciones de Trabajo:**
- Puedes presentar quejas formales en tu inspección regional
- No necesitas abogado para presentar queja

---

## 🔒 Privacidad y Datos Personales

### Qué NO Recopilamos

Este proyecto, en su versión open source autohosteada:
- ❌ NO almacena tus preguntas de forma identificable
- ❌ NO recopila información personal
- ❌ NO comparte datos con terceros
- ❌ NO usa cookies de tracking

### APIs de Terceros

El sistema utiliza APIs externas que tienen sus propias políticas:
- **Google Gemini API:** Para generación de respuestas
- **Jina Embeddings API:** Para búsqueda semántica

**Importante:** Tus consultas son procesadas por estas APIs. Revisa sus políticas de privacidad:
- Google: [https://policies.google.com/privacy](https://policies.google.com/privacy)
- Jina: [https://jina.ai/privacy/](https://jina.ai/privacy/)

### Recomendaciones de Privacidad

- ❌ NO incluyas información personal identificable en tus preguntas
- ❌ NO compartas documentos confidenciales con el sistema
- ❌ NO menciones nombres de empresas o personas específicas
- ✅ Haz preguntas generales y anónimas

---

## 🐛 Reportar Errores o Respuestas Incorrectas

Si encuentras que el sistema dio una respuesta incorrecta o incompleta:

1. **Abre un Issue en GitHub:** [Crear issue](../../issues/new?template=respuesta_incorrecta.md)
2. **Incluye:**
   - La pregunta que hiciste
   - La respuesta que recibiste
   - Por qué crees que es incorrecta
   - La respuesta correcta (si la conoces)
   - Artículos del CST relevantes

Esto nos ayuda a mejorar el sistema continuamente.

---

## ⚖️ Responsabilidad y Garantías

### Exención de Responsabilidad

Los desarrolladores, contribuidores y mantenedores de este proyecto:

- **NO se hacen responsables** por decisiones tomadas basándose en la información proporcionada por este sistema
- **NO garantizan** la exactitud, completitud o actualidad de las respuestas
- **NO asumen responsabilidad** por pérdidas, daños o consecuencias derivadas del uso de este sistema

### Uso Bajo Tu Propio Riesgo

Al usar este sistema, aceptas que:
- Es una herramienta educativa e informativa
- La información puede contener errores
- No sustituye asesoría legal profesional
- Usas la información bajo tu propia responsabilidad

---

## 📄 Licencia del Software

Este proyecto está licenciado bajo la **Licencia MIT** (ver archivo `LICENSE`).

Esto significa que puedes:
- ✅ Usar el software comercial o personalmente
- ✅ Modificar el código fuente
- ✅ Distribuir el software
- ✅ Sublicenciar el software

Bajo las condiciones de:
- Incluir el aviso de copyright y licencia original
- El software se proporciona "tal cual", sin garantías

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Al contribuir:
- Aceptas que tu contribución será licenciada bajo MIT
- Garantizas que tienes derecho de licenciar tu contribución
- Ver `CONTRIBUTING.md` para más detalles

---

## 📧 Contacto

Para preguntas sobre aspectos legales del proyecto:
- **Issues:** [GitHub Issues](../../issues)
- **Discusiones:** [GitHub Discussions](../../discussions)

**Nota Final:** Este documento se actualiza periódicamente. Fecha última actualización: Enero 2026

---

## 📚 Referencias Legales

- **Código Sustantivo del Trabajo:** Decreto 2663 de 1950 (Código Laboral Colombiano)
- **Ministerio del Trabajo:** [https://www.mintrabajo.gov.co/](https://www.mintrabajo.gov.co/)
- **Normativa Laboral Colombiana:** Disponible en [https://www.suin-juriscol.gov.co/](https://www.suin-juriscol.gov.co/)
