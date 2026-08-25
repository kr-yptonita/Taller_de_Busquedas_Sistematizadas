# Indexación de Búsquedas Sistematizadas

Este directorio contiene las exportaciones de las búsquedas sistematizadas realizadas el 17 de agosto de 2026. Los archivos se encuentran organizados jerárquicamente por iteración del algoritmo, idioma y base de datos, en formatos estándar (.ris, .csv, .txt) listos para su importación a gestores bibliográficos o software de bibliometría. También se incluyen visualizaciones (archivos .svg) generadas directamente por las plataformas de búsqueda.

## Estructura del Directorio

*   **`Full/`**: Resultados del **Algoritmo General** (cadena canónica completa de 4 dominios).
    *   `Español/`: Resultados para la búsqueda en español.
        *   `WoS/`: Exportaciones de Web of Science (`.ris`, gráficos `.svg`).
    *   `Inglés/`: Resultados para la búsqueda en inglés.
        *   `Scopus/`: Exportaciones de Scopus (`.ris`, `.csv`, gráficos `.svg`).
        *   `WoS/`: Exportaciones de Web of Science (`.ris`, `.txt`, `.xls`, gráficos `.svg`).

*   **`Iterativos/`**: Resultados de las 4 estrategias ajustadas (omitiendo un dominio a la vez).
    *   **`Iteración 1/`** (Sin Dominio de Percepción):
        *   `Inglés/`: OpenAlex (`.csv`, `.txt`), Scopus (`.csv`, `.ris`, gráficos), WoS (`.ris`, gráficos).
    *   **`Iteración 2/`** (Sin Dominio de Métricas):
        *   `Español/`: WoS (`.ris`, gráficos).
        *   `Inglés/`: OpenAlex (`.csv`, `.txt`), Scopus (`.csv`, `.ris`, gráficos), WoS (`.ris`, gráficos).
    *   **`Iteración 3/`** (Sin Dominio de Medio):
        *   `Español/`: WoS (`.ris`, gráficos).
        *   `Inglés/`: Scopus (`.csv`, `.ris`, gráficos), WoS (`.ris`, gráficos).
    *   **`Iteración 4/`** (Sin Dominio de Fenómeno):
        *   `Español/`: Scopus (`.csv`, `.ris`, gráficos), WoS (`.ris`, gráficos).
        *   `Inglés/`: OpenAlex (`.csv`), Scopus (`.csv`, `.ris`, gráficos), WoS (`.ris`, gráficos).

*   **`Scholar/`**: Capturas de pantalla (`.jpg`) de evidencia de búsqueda generadas de Google Scholar.
*   **`Resultados 17-08-2026`**: Resumen en texto plano de la recuperación de artículos y términos ignorados.
*   **`Parametros de Búsqueda.jpg`**: Imagen con los detalles de los parámetros o filtros de búsqueda utilizados en las bases de datos.