# E57 Point Cloud Downsampler

Riduce la dimensione dei file di nuvole di punti in formato E57, creati da scanner laser 3D (Leica, Faro, Trimble, ecc.).

Il file E57 originale **non viene modificato**. Viene creato un nuovo file più leggero compatibile con CloudCompare, QGIS, Autodesk ReCap e altri software per nuvole di punti.

## Contenuto della cartella

| File | Descrizione |
|------|-------------|
| `E57 Downsampler.bat` | L'unico file da aprire |
| `core.py` | Codice che fa il lavoro di riduzione |
| `gui.py` | Codice dell'interfaccia grafica |
| `requirements.txt` | Lista delle librerie necessarie |
| `LEGGIMI.txt` | Istruzioni in formato testo |

## Come si usa

### Passo 1 — Installare Python (solo la prima volta)

1. Andare su <https://www.python.org/downloads/>
2. Cliccare il bottone "Download Python 3.x.x"
3. Aprire il file scaricato (`python-3.x.x-amd64.exe`)
4. **IMPORTANTE** — Spuntare la casella **"Add Python to PATH"** in basso nella schermata di installazione. Senza questa opzione il programma non funzionerà.
5. Cliccare "Install Now"
6. **Riavviare il computer** al termine dell'installazione

### Passo 2 — Avviare il programma

1. Fare **doppio click** su `E57 Downsampler.bat`
2. La prima volta si aprirà una finestra che scarica e installa le librerie (2-5 minuti, serve internet). Avviene solo la prima volta.
3. Si aprirà l'interfaccia grafica.

### Passo 3 — Utilizzare il programma

1. Cliccare **"Sfoglia"** e selezionare il file `.e57`
2. Il programma analizzerà il file e mostrerà le informazioni (dimensione, numero di punti, ecc.)
3. Scegliere il **livello di dettaglio**:

| Voxel | Uso consigliato |
|-------|-----------------|
| **3 mm** | Massimo dettaglio. Modanature, tubazioni, spigoli fini tutti visibili. File risultante ancora abbastanza grande. |
| **5 mm** | **Consigliato per rilievi di edifici.** Sezioni pulite, spessori murari e dimensioni di vani misurabili. Buon compromesso qualità/dimensione. |
| **10 mm** | Misure generali: altezze dei piani, larghezze, distanze tra pareti. Elementi sottili meno definiti. |
| **20 mm** | Solo volumetrie e ingombri generali. Non adatto per misurazioni di dettaglio. |

4. Scegliere il **formato di output** (LAZ consigliato, file molto più piccolo)
5. Cliccare **"Avvia downsampling"**
6. Scegliere dove salvare il file di output
7. Attendere il completamento

## Avvisi di sicurezza di Windows

All'apertura del file `.bat`, Windows potrebbe mostrare avvisi di sicurezza. Questo è **normale** per i file `.bat` scaricati da internet.

### "Windows ha protetto il PC" (SmartScreen)

> Cliccare "Ulteriori informazioni" (o "More info"), poi "Esegui comunque" (o "Run anyway").

L'avviso appare perché il file non ha una firma digitale. Il `.bat` è un semplice script di testo apribile con il Blocco Note per verificarne il contenuto.

### "Vuoi consentire a questa app di apportare modifiche al dispositivo?" (UAC)

> Cliccare "Sì". Può apparire durante l'installazione delle librerie Python.

### Windows Firewall / Antivirus

Alcuni antivirus potrebbero segnalare il file `.bat` o pip come sospetto.

- Aggiungere un'eccezione per la cartella del programma
- Oppure disattivare temporaneamente l'antivirus durante la prima installazione

Se l'antivirus blocca l'installazione: aprire le impostazioni dell'antivirus, cercare "Eccezioni" o "Exclusions", aggiungere il percorso della cartella del programma, e riprovare.

### Perché questi avvisi?

Windows li mostra per qualsiasi file `.bat` scaricato da internet non firmato digitalmente. Non indica presenza di virus o malware. È possibile verificare personalmente cosa fa il programma aprendo i file con un editor di testo. Le librerie scaricate (`pye57`, `open3d`, `numpy`, `laspy`) sono tutte open source, pubblicate su PyPI e utilizzate da migliaia di professionisti nel settore del rilievo 3D.

## Risoluzione dei problemi

### "Python non trovato"

Python non è installato o non è nel PATH.

1. Verificare di aver installato Python da python.org
2. Verificare di aver spuntato "Add Python to PATH"
3. Riavviare il computer dopo l'installazione
4. Se Python è stato installato senza PATH: aprire "Installazione applicazioni", cercare "Python", cliccare "Modifica" > "Modify", spuntare "Add Python to PATH". Oppure disinstallare e reinstallare.

### "Errore nell'installazione delle librerie"

| Causa | Soluzione |
|-------|-----------|
| Nessuna connessione internet | Connettersi e riprovare |
| Antivirus che blocca pip | Aggiungere un'eccezione o disattivare temporaneamente |
| `Microsoft Visual C++ 14.0 or greater is required` | Installare [Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/): scaricare "Build Tools for Visual Studio", selezionare "Sviluppo di applicazioni desktop con C++", installare e riprovare |
| Spazio su disco insufficiente | Le librerie occupano ~500 MB. Servono almeno 1 GB liberi su C: |

### La finestra si apre e si chiude subito

1. Aprire il Prompt dei comandi (`Windows+R`, digitare `cmd`, premere Invio)
2. Navigare nella cartella del programma: `cd "percorso\della\cartella"`
3. Eseguire manualmente: `"E57 Downsampler.bat"`
4. Sarà possibile leggere il messaggio di errore prima della chiusura della finestra

### "Errore nell'analisi" alla selezione del file

- Il file potrebbe essere corrotto o non essere un vero E57
- Verificare che il file si apra in altri software (es. CloudCompare)
- Se il file è su un disco di rete, copiarlo in locale

### Il programma si blocca durante il processing

- Per file molto grandi (>30 GB) il processo può richiedere 30-60 minuti
- Requisiti RAM:

| Dimensione file | RAM minima |
|-----------------|------------|
| fino a 10 GB | 8 GB |
| 10-30 GB | 16 GB |
| > 30 GB | 32 GB |

- Chiudere altri programmi pesanti durante l'elaborazione
- Con poca RAM disponibile, provare con un voxel più grande (10 mm o 20 mm)

### Il file di output è troppo grande / troppo piccolo

- **Troppo grande:** usare un voxel più grande (10-20 mm) e/o il formato LAZ
- **Troppo piccolo:** usare un voxel più piccolo (3 mm). Non è possibile aumentare la densità oltre quella originale.

### Impossibile aprire il file LAZ risultante

- **CloudCompare:** aprire direttamente il file `.laz`
- **QGIS:** installare il plugin LAStools
- **Autodesk ReCap:** importare come nuovo progetto
- Se il software in uso non supporta LAZ, ripetere il downsampling scegliendo LAS o E57

## Reinstallazione da zero

1. Eliminare la cartella `.venv` nella cartella del programma (potrebbe essere nascosta: Esplora File > Visualizza > Mostra elementi nascosti)
2. Fare doppio click su `E57 Downsampler.bat` — l'installazione verrà ripetuta

## Note tecniche

**Cosa fa il programma:** il file E57 contiene una nuvola di milioni (o miliardi) di punti 3D. Il programma divide lo spazio in una griglia di cubi (voxel) della dimensione scelta (es. 5 mm) e tiene un solo punto per ogni cubo. Questo riduce enormemente il numero di punti mantenendo una distribuzione uniforme.

**File originale:** il file E57 originale non viene MAI modificato o cancellato. Viene creato un nuovo file separato.

**Formati di output:**

| Formato | Descrizione |
|---------|-------------|
| **LAZ** | Compresso, il più efficiente in termini di spazio su disco |
| **LAS** | Come LAZ ma senza compressione. Più grande ma compatibile con qualsiasi software |
| **E57** | Stesso formato dell'originale |

**Librerie utilizzate:**

| Libreria | Uso | Licenza |
|----------|-----|---------|
| `pye57` | Lettura/scrittura file E57 | MIT |
| `open3d` | Elaborazione nuvole di punti | MIT |
| `numpy` | Calcolo numerico | BSD |
| `laspy` | Lettura/scrittura file LAS/LAZ | BSD |

**Dove vengono installate le librerie:** nella cartella `.venv` all'interno della cartella del programma. Non modificano il sistema operativo né altre installazioni di Python. Per disinstallare tutto, è sufficiente eliminare la cartella `.venv`.
