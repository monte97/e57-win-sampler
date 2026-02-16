═══════════════════════════════════════════════════════════════
  E57 POINT CLOUD DOWNSAMPLER — LEGGIMI
═══════════════════════════════════════════════════════════════


COS'È QUESTO PROGRAMMA
───────────────────────────────────────────────────────────────
Questo programma riduce la dimensione dei file di nuvole di
punti in formato E57, creati da scanner laser 3D (come Leica,
Faro, Trimble, ecc.).

Il file E57 originale non viene modificato. Viene creato un
nuovo file più leggero che puoi aprire con CloudCompare, QGIS,
Autodesk ReCap, o altri software per nuvole di punti.


COSA CONTIENE QUESTA CARTELLA
───────────────────────────────────────────────────────────────
  E57 Downsampler.bat  ← L'unico file che devi aprire
  core.py              ← Codice che fa il lavoro di riduzione
  gui.py               ← Codice dell'interfaccia grafica
  requirements.txt     ← Lista delle librerie necessarie
  LEGGIMI.txt          ← Questo file


COME SI USA
───────────────────────────────────────────────────────────────

  PASSO 1: Installa Python (solo la prima volta)
  ─────────────────────────────────────────────────
  Il programma ha bisogno di Python per funzionare.

  1. Apri il browser e vai su:
     https://www.python.org/downloads/

  2. Clicca il bottone grande "Download Python 3.x.x"

  3. Apri il file scaricato (python-3.x.x-amd64.exe)

  4. !! IMPORTANTE !!
     Nella schermata di installazione, in basso,
     SPUNTA la casella:

         [✓] Add Python to PATH

     Se non spunti questa casella, il programma non
     funzionerà. Se hai già installato Python senza
     questa opzione, disinstallalo e reinstallalo
     con la casella spuntata.

  5. Clicca "Install Now"

  6. Al termine dell'installazione, RIAVVIA il computer


  PASSO 2: Avvia il programma
  ─────────────────────────────────────────────────
  1. Fai DOPPIO CLICK su "E57 Downsampler.bat"

  2. La prima volta si aprirà una finestra nera che
     scarica e installa le librerie necessarie.
     Questo richiede 2-5 minuti e una connessione
     internet. Avviene solo la prima volta.

  3. Si aprirà l'interfaccia grafica del programma.


  PASSO 3: Usa il programma
  ─────────────────────────────────────────────────
  1. Clicca "Sfoglia" e seleziona il tuo file .e57

  2. Il programma analizzerà il file e mostrerà le
     informazioni (dimensione, numero di punti, ecc.)

  3. Scegli il livello di dettaglio:

     • 3mm — Massimo dettaglio. Modanature, tubazioni,
       spigoli fini tutti visibili. File risultante
       ancora abbastanza grande.

     • 5mm — CONSIGLIATO per rilievi di edifici.
       Le sezioni restano pulite, puoi misurare
       spessori murari e dimensioni di vani.
       Buon compromesso tra qualità e dimensione.

     • 10mm — Per misure generali: altezze dei piani,
       larghezze, distanze tra pareti. Elementi
       sottili (davanzali, cornici) meno definiti.

     • 20mm — Solo volumetrie e ingombri generali.
       Non adatto per misurazioni di dettaglio.

  4. Scegli il formato di output:
     LAZ è il più efficiente (file molto più piccolo).
     È compatibile con CloudCompare, QGIS, ReCap, ecc.

  5. Clicca "Avvia downsampling"

  6. Scegli dove salvare il file di output

  7. Attendi il completamento (la barra di progresso
     e il log in basso mostrano cosa sta succedendo)


═══════════════════════════════════════════════════════════════
  AVVISI DI SICUREZZA DI WINDOWS
═══════════════════════════════════════════════════════════════

Quando apri il file .bat, Windows potrebbe mostrare uno o
più avvisi di sicurezza. Questo è NORMALE per i file .bat
scaricati da internet. Ecco come gestirli:


AVVISO: "Windows ha protetto il PC"  (SmartScreen)
───────────────────────────────────────────────────────────────
Appare una schermata blu con scritto:
"Microsoft Defender SmartScreen ha impedito l'avvio di
un'app non riconosciuta"

  → Clicca "Ulteriori informazioni" (o "More info")
  → Poi clicca "Esegui comunque" (o "Run anyway")

Questo avviso appare perché il file non ha una firma
digitale di un editore noto. Il file .bat è un semplice
script di testo che puoi aprire con il Blocco Note per
verificarne il contenuto: non fa nient'altro che cercare
Python, installare le librerie, e avviare l'interfaccia.


AVVISO: "Vuoi consentire a questa app di apportare
         modifiche al dispositivo?" (UAC)
───────────────────────────────────────────────────────────────
  → Clicca "Sì"

Questo avviso può apparire durante l'installazione delle
librerie Python.


AVVISO: Windows Firewall / Antivirus
───────────────────────────────────────────────────────────────
Alcuni antivirus potrebbero segnalare il file .bat o il
processo pip (che scarica le librerie) come sospetto.

  → Aggiungi un'eccezione per la cartella del programma
  → Oppure disattiva temporaneamente l'antivirus durante
    la prima installazione, poi riattivalo

Se l'antivirus blocca l'installazione:
  1. Apri le impostazioni dell'antivirus
  2. Cerca "Eccezioni" o "Exclusions"
  3. Aggiungi il percorso della cartella del programma
  4. Riprova


PERCHÉ QUESTI AVVISI?
───────────────────────────────────────────────────────────────
Windows mostra questi avvisi per qualsiasi file .bat
scaricato da internet che non è firmato digitalmente.
È un comportamento normale e non indica la presenza di
virus o malware.

Se vuoi verificare personalmente cosa fa il programma:
  • Clicca col tasto destro su "E57 Downsampler.bat"
  • Seleziona "Modifica" (si apre nel Blocco Note)
  • Puoi leggere tutti i comandi che esegue

I file .py (core.py e gui.py) sono allo stesso modo
leggibili con un qualsiasi editor di testo.

Le librerie scaricate (pye57, open3d, numpy, laspy) sono
tutte open source, pubblicate su PyPI (il repository
ufficiale di Python) e utilizzate da migliaia di
professionisti nel settore del rilievo 3D.


═══════════════════════════════════════════════════════════════
  RISOLUZIONE DEI PROBLEMI
═══════════════════════════════════════════════════════════════


PROBLEMA: "Python non trovato"
───────────────────────────────────────────────────────────────
Causa: Python non è installato o non è nel PATH.

Soluzione:
  1. Verifica di aver installato Python da python.org
  2. Verifica di aver spuntato "Add Python to PATH"
  3. Riavvia il computer dopo l'installazione
  4. Se hai già installato Python senza PATH:
     - Apri "Installazione applicazioni" di Windows
     - Cerca "Python"
     - Clicca "Modifica" → "Modify"
     - Spunta "Add Python to PATH"
     - Oppure disinstalla e reinstalla con PATH attivo


PROBLEMA: "Errore nell'installazione delle librerie"
───────────────────────────────────────────────────────────────
Cause possibili:

  a) Nessuna connessione internet
     → Connettiti a internet e riprova

  b) Antivirus che blocca pip
     → Aggiungi un'eccezione o disattiva temporaneamente

  c) Errore di compilazione di pye57 — appare un messaggio
     tipo "Microsoft Visual C++ 14.0 or greater is required"

     → Installa Visual C++ Build Tools:
       1. Vai su:
          https://visualstudio.microsoft.com/visual-cpp-build-tools/
       2. Scarica "Build Tools for Visual Studio"
       3. Durante l'installazione, seleziona
          "Sviluppo di applicazioni desktop con C++"
       4. Installa e riprova

     Nota: questo è necessario perché la libreria pye57
     ha componenti scritti in C++ che devono essere
     compilati durante l'installazione.

  d) Spazio su disco insufficiente
     → Le librerie occupano circa 500MB. Verifica di avere
       almeno 1GB libero sul disco C:


PROBLEMA: La finestra si apre e si chiude subito
───────────────────────────────────────────────────────────────
  1. Apri il Prompt dei comandi:
     - Premi Windows+R
     - Digita "cmd" e premi Invio

  2. Naviga nella cartella del programma:
     cd "percorso\della\cartella"

  3. Esegui manualmente:
     "E57 Downsampler.bat"

  4. Ora puoi leggere il messaggio di errore prima
     che la finestra si chiuda


PROBLEMA: "Errore nell'analisi" quando seleziono il file
───────────────────────────────────────────────────────────────
  - Il file potrebbe essere corrotto o non essere un vero E57
  - Verifica che il file si apra in altri software (es.
    CloudCompare) prima di riprovare
  - Se il file è su un disco di rete, copialo in locale


PROBLEMA: Il programma si blocca durante il processing
───────────────────────────────────────────────────────────────
  - Per file molto grandi (>30GB) il processo può richiedere
    anche 30-60 minuti, a seconda del PC
  - Verifica di avere sufficiente RAM libera:
    - File fino a 10GB: almeno 8GB di RAM
    - File 10-30GB: almeno 16GB di RAM
    - File >30GB: almeno 32GB di RAM
  - Chiudi altri programmi pesanti durante l'elaborazione
  - Se hai poca RAM, prova con un voxel più grande (es. 10mm
    o 20mm) — il processing sarà più veloce


PROBLEMA: Il file di output è troppo grande / troppo piccolo
───────────────────────────────────────────────────────────────
  Troppo grande:
  → Usa un voxel più grande (es. 10mm o 20mm)
  → Usa il formato LAZ che comprime il file

  Troppo piccolo / pochi punti:
  → Usa un voxel più piccolo (es. 3mm)
  → Nota: non è possibile aumentare la densità oltre
    quella originale


PROBLEMA: Non riesco ad aprire il file LAZ risultante
───────────────────────────────────────────────────────────────
  CloudCompare: apri direttamente il file .laz
  QGIS: installa il plugin LAStools
  Autodesk ReCap: importa come nuovo progetto
  Se il tuo software non supporta LAZ, rifai il
  downsampling scegliendo il formato LAS o E57


═══════════════════════════════════════════════════════════════
  COME REINSTALLARE DA ZERO
═══════════════════════════════════════════════════════════════

Se qualcosa va storto e vuoi ripartire da zero:

  1. Nella cartella del programma, elimina la cartella ".venv"
     (potrebbe essere nascosta: in Esplora File, vai su
     Visualizza → Mostra elementi nascosti)

  2. Fai doppio click su "E57 Downsampler.bat"
     — ripeterà l'installazione delle librerie


═══════════════════════════════════════════════════════════════
  NOTE TECNICHE
═══════════════════════════════════════════════════════════════

Cosa fa il programma:
  Il file E57 contiene una nuvola di milioni (o miliardi) di
  punti 3D. Il programma divide lo spazio in una griglia di
  cubi (voxel) della dimensione scelta (es. 5mm) e tiene un
  solo punto per ogni cubo. Questo riduce enormemente il
  numero di punti mantenendo una distribuzione uniforme.

File originale:
  Il file E57 originale non viene MAI modificato o cancellato.
  Viene creato un nuovo file separato.

Formati di output:
  LAZ — Formato compresso standard per nuvole di punti.
        Il più efficiente in termini di spazio su disco.
  LAS — Come LAZ ma senza compressione. Più grande ma
        compatibile con qualsiasi software.
  E57 — Stesso formato dell'originale.

Librerie utilizzate:
  pye57    — Lettura/scrittura file E57 (open source, MIT)
  open3d   — Elaborazione nuvole di punti (open source, MIT)
  numpy    — Calcolo numerico (open source, BSD)
  laspy    — Lettura/scrittura file LAS/LAZ (open source, BSD)

Dove vengono installate le librerie:
  Le librerie vengono installate nella cartella ".venv"
  all'interno della cartella del programma. Non modificano
  il sistema operativo né altre installazioni di Python.
  Per disinstallare tutto, basta eliminare la cartella ".venv".
