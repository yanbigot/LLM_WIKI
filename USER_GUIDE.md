# Guide Utilisateur

## 1. Vue d'ensemble

`Knowledge Compiler` est un outil batch local en Python.

Son rôle est de transformer un corpus documentaire hétérogène en artefacts de connaissance structurés, inspectables et réutilisables.

Le pipeline :

1. ingère les fichiers source ;
2. normalise leur contenu ;
3. classe chaque document par profil ;
4. découpe le contenu en chunks ;
5. compile ces chunks avec un backend LLM ;
6. valide et répare la sortie si nécessaire ;
7. consolide les résultats ;
8. exporte des formats lisibles.

Le système n'est pas un chatbot.  
Les documents source restent la vérité de référence.

## 2. Formats d'entrée pris en charge

Documents source :

- `.txt`
- `.md`
- `.html`
- `.pdf`
- `.csv`
- `.xlsx`
- `.pptx`
- `.json`

Documents de référence / test :

- `.json`
- `.csv`
- `.xlsx`

Cas particulier des ground truths :

- si le chemin contient `ground_truth`, `ground-truth` ou `groundtruth`, le fichier est traité comme une référence de test ;
- il est ingéré et normalisé ;
- il est classé avec le profil `ground_truth_reference` ;
- il n'est pas envoyé dans le flux métier de chunking / compilation.

## 3. Profils de source disponibles

- `policy_pdf`
- `policy_docint_json`
- `faq_html`
- `faq_spreadsheet`
- `meeting_transcript`
- `markdown_note`
- `unknown_generic`
- `ground_truth_reference`

## 4. Tâches disponibles

- `faq_extraction`
- `rules_extraction`
- `concept_extraction`
- `entity_relation_extraction`
- `meeting_extraction`

## 5. Installation

### 5.1 Prérequis

- Python `3.9+`
- PowerShell
- optionnel :
  - Ollama pour le backend `ollama`
  - un endpoint compatible OpenAI API pour le backend `openai`

### 5.2 Création de l'environnement

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

### 5.3 Dépendances utiles selon les formats

Le projet inclut notamment :

- `beautifulsoup4` pour HTML
- `pypdf` pour PDF
- `openpyxl` pour Excel
- `python-pptx` pour PowerPoint
- `httpx` pour les backends distants

### 5.4 Vérification rapide

```powershell
python -m app.main --help
```

## 6. Organisation recommandée des données

Placer les fichiers d'entrée dans `data/raw`.

Exemples :

- `data/raw/policies/security_policy.pdf`
- `data/raw/faq/help_center.html`
- `data/raw/faq/support.csv`
- `data/raw/faq/support.xlsx`
- `data/raw/meetings/team_sync.md`
- `data/raw/slides/project_overview.pptx`
- `data/raw/ground_truths/faq_ground_truth.json`

## 7. Répertoires produits par le pipeline

Le pipeline écrit des artefacts à chaque étape.

- `data/ingested`
  Contient les objets `Document` sérialisés en JSON.
- `data/normalized`
  Contient les documents nettoyés et structurés.
- `data/chunks`
  Contient les chunks prêts pour compilation.
- `data/compiled/<task>`
  Contient les résultats détaillés chunk par chunk.
- `data/validated/<task>`
  Contient les sorties finales retenues après validation.
- `data/consolidated/<task>`
  Contient les regroupements au niveau document et corpus.
- `data/exports/<task>/<format>`
  Contient les fichiers d'export finaux.
- `data/reports`
  Contient les rapports d'exécution et d'avertissements.

## 8. Fonctionnement détaillé, étape par étape

### 8.1 Ingestion

Commande :

```powershell
python -m app.main ingest --input .\data\raw
```

Ce que fait cette étape :

- parcourt récursivement le répertoire d'entrée ;
- choisit un loader selon l'extension ;
- convertit chaque fichier en objet `Document` ;
- écrit un fichier JSON dans `data/ingested`.

Selon le format :

- `txt` / `md` : lecture brute du texte ;
- `html` : lecture du fichier HTML brut ;
- `pdf` : extraction du texte ;
- `csv` : conversion des lignes en texte structuré ;
- `xlsx` : conversion des feuilles Excel en texte structuré ;
- `pptx` : extraction du texte slide par slide ;
- `json` source : extraction du texte depuis la structure JSON ;
- `json` Document Intelligence : récupération prioritaire du contenu OCR / layout consolidé ;
- `json` ground truth : stockage comme document de référence.

Exemple pour un CSV FAQ :

```text
Row 1
question: How do I reset my password?
answer: Use the reset link.
category: account
```

Ce qu'il faut vérifier :

- qu'un JSON a été créé dans `data/ingested` ;
- que `source_type` et `metadata` sont corrects ;
- que `raw_text` est exploitable.

### 8.2 Normalisation

Commande :

```powershell
python -m app.main normalize
```

Ce que fait cette étape :

- recharge les documents ingérés ;
- nettoie le texte ;
- retire certaines structures inutiles ;
- détecte des sections ;
- écrit les résultats dans `data/normalized`.

Détails par type :

- HTML : suppression de `script`, `style`, `noscript`
- PDF : tentative de retrait de lignes répétées
- CSV / Excel : conservation du texte tabulaire déjà linéarisé
- PPTX : conservation du texte extrait des slides

Ce qu'il faut vérifier :

- `normalized_text` est plus propre que `raw_text` ;
- `sections` existe et contient un découpage plausible ;
- `metadata.source_type` est toujours présent.

### 8.3 Classification

Commande :

```powershell
python -m app.main classify
```

Override manuel possible :

```powershell
python -m app.main classify --profile-override faq_spreadsheet
```

Ce que fait cette étape :

- relit le texte normalisé ;
- détecte des signaux métier ;
- attribue un `profile_id`.

Exemples de routage :

- HTML orienté questions / réponses : `faq_html`
- CSV / Excel orienté FAQ : `faq_spreadsheet`
- transcript de réunion : `meeting_transcript`
- markdown documentaire : `markdown_note`
- PDF normatif : `policy_pdf`
- JSON Document Intelligence normatif : `policy_docint_json`
- JSON FAQ ou table de questions / réponses : `faq_spreadsheet`
- document non classé : `unknown_generic`
- ground truth : `ground_truth_reference`

Pourquoi c'est important :

- le profil détermine le chunking ;
- le profil détermine les prompt packs par défaut ;
- le profil détermine les schémas de sortie.

### 8.4 Chunking

Commande :

```powershell
python -m app.main chunk
```

Ce que fait cette étape :

- charge les documents normalisés ;
- lit la stratégie de chunking depuis le profil ;
- crée des objets `Chunk` ;
- écrit un fichier JSON par document dans `data/chunks`.

Le chunk contient notamment :

- `chunk_id`
- `doc_id`
- `profile_id`
- `section_title`
- `text`
- `position`

Important :

- les documents ground truth ne sont pas chunkés ;
- ils restent disponibles dans `ingested` et `normalized`, mais sortent du flux métier ici.

### 8.5 Compilation

Commande avec backend de test :

```powershell
python -m app.main compile --task faq_extraction --backend mock
```

Commande avec Ollama :

```powershell
python -m app.main compile --task faq_extraction --backend ollama
```

Commande avec backend compatible OpenAI :

```powershell
python -m app.main compile --task faq_extraction --backend openai
```

Options importantes :

- `--task`
- `--backend`
- `--prompt-pack`
- `--doc-id`
- `--limit`
- `--dry-run`

Exemples :

```powershell
python -m app.main compile --task faq_extraction --backend mock
python -m app.main compile --task rules_extraction --backend ollama --limit 20
python -m app.main compile --task concept_extraction --backend openai --doc-id notes-123456789abc
python -m app.main compile --task faq_extraction --backend mock --dry-run
```

Ce qui se passe exactement :

1. le système charge les chunks ;
2. il récupère le profil du document ;
3. il sélectionne un prompt pack ;
4. il rend le `system_prompt` et le `user_prompt` ;
5. il appelle le backend LLM ;
6. il parse la réponse en JSON ;
7. il valide la structure avec le schéma attendu ;
8. il tente une réparation si la sortie est invalide ;
9. il écrit tous les artefacts dans `compiled` et `validated`.

Ce qu'on retrouve dans `data/compiled/<task>` :

- le prompt rendu ;
- la réponse brute du modèle ;
- la sortie parsée ;
- la sortie réparée si disponible ;
- le statut de validation ;
- les warnings.

### 8.6 Consolidation

Commande :

```powershell
python -m app.main consolidate --task faq_extraction
```

Ce que fait cette étape :

- lit les sorties validées ;
- ignore les sorties invalides ;
- regroupe les artefacts valides au niveau document ;
- déduplique certains éléments ;
- génère un `corpus_summary.json`.

Exemple de résultat consolidé pour `faq_extraction` :

- résumé du document ;
- liste FAQ ;
- règles ;
- exceptions ;
- concepts.

### 8.7 Export

Export JSON :

```powershell
python -m app.main export --task faq_extraction --format json
```

Export wiki Markdown :

```powershell
python -m app.main export --task faq_extraction --format markdown
```

Export FAQ Markdown :

```powershell
python -m app.main export --task faq_extraction --format faq_markdown
```

Ce que fait cette étape :

- transforme les sorties consolidées ;
- les réécrit dans un format lisible et réutilisable.

## 9. Exécution complète en une seule commande

Commande :

```powershell
python -m app.main run --input .\data\raw --task faq_extraction --backend mock
```

Cette commande enchaîne :

1. `ingest`
2. `normalize`
3. `classify`
4. `chunk`
5. `compile`
6. `consolidate`

Note :

- `run` n'exécute pas automatiquement `export` ;
- lancer `export` ensuite selon le format voulu.

## 10. Backends LLM

### 10.1 Backend `mock`

Usage :

```powershell
python -m app.main compile --task faq_extraction --backend mock
```

Utilité :

- test rapide du pipeline ;
- validation du stockage des artefacts ;
- développement sans dépendance externe.

### 10.2 Backend `ollama`

Variables d'environnement typiques :

```powershell
$env:OLLAMA_BASE_URL="http://localhost:11434"
$env:OLLAMA_MODEL="llama3.1"
```

Puis :

```powershell
python -m app.main compile --task faq_extraction --backend ollama
```

### 10.3 Backend `openai`

Variables d'environnement typiques :

```powershell
$env:OPENAI_API_KEY="your_api_key"
$env:OPENAI_BASE_URL="https://api.openai.com/v1"
$env:OPENAI_MODEL="gpt-4o-mini"
```

Puis :

```powershell
python -m app.main compile --task faq_extraction --backend openai
```

## 11. Cas d'usage concrets

### 11.1 Construire une FAQ à partir d'un CSV

```powershell
python -m app.main ingest --input .\data\raw
python -m app.main normalize
python -m app.main classify
python -m app.main chunk
python -m app.main compile --task faq_extraction --backend ollama
python -m app.main consolidate --task faq_extraction
python -m app.main export --task faq_extraction --format faq_markdown
```

### 11.2 Compiler des slides PPTX en wiki Markdown

```powershell
python -m app.main ingest --input .\data\raw
python -m app.main normalize
python -m app.main classify
python -m app.main chunk
python -m app.main compile --task concept_extraction --backend ollama
python -m app.main consolidate --task concept_extraction
python -m app.main export --task concept_extraction --format markdown
```

### 11.3 Préparer des ground truths sans les compiler

Déposer les fichiers dans un chemin du type :

- `data/raw/ground_truths/faq_ground_truth.json`
- `data/raw/ground_truths/faq_ground_truth.csv`

Puis lancer normalement :

```powershell
python -m app.main ingest --input .\data\raw
python -m app.main normalize
python -m app.main classify
python -m app.main chunk
```

Résultat :

- les ground truths sont présents dans `ingested` et `normalized` ;
- ils ne sont pas présents dans `chunks`.

## 12. Prompt packs, profils et schémas

Le projet repose sur trois niveaux configurables.

### 12.1 Profils

Dans `profiles/*.yaml` :

- stratégie de chunking ;
- prompt packs par défaut ;
- schémas par tâche ;
- logique métier de routage.

### 12.2 Prompt packs

Dans `prompts/**/*.yaml` :

- `system_prompt`
- `user_template`
- contraintes
- hints de modèle
- schéma attendu

### 12.3 Schémas

Dans `schemas/*.json` :

- structure des sorties attendues ;
- validation stricte ;
- contrat de sortie stable.

## 13. Comment lire les artefacts

### 13.1 `ingested`

On y trouve le document brut converti en JSON.

Champs utiles :

- `doc_id`
- `source_path`
- `source_type`
- `raw_text`
- `metadata`

### 13.2 `normalized`

On y trouve le texte nettoyé et les sections.

Champs utiles :

- `normalized_text`
- `sections`
- `profile_id`

### 13.3 `compiled`

On y trouve le détail complet de la compilation.

Champs utiles :

- `prompt_pack_id`
- `schema_name`
- `rendered_prompt`
- `raw_response_text`
- `parsed_output`
- `repaired_output`
- `validation_passed`
- `warnings`

### 13.4 `validated`

On y trouve la sortie finale retenue pour la suite du pipeline.

### 13.5 `consolidated`

On y trouve les artefacts regroupés par document et par tâche.

### 13.6 `reports`

Fichiers attendus :

- `compilation_report.json`
- `warnings_report.json`

## 14. Bonnes pratiques

- commencer avec `--backend mock` ;
- tester d'abord sur 2 ou 3 documents ;
- inspecter les chunks avant d'évaluer la qualité du LLM ;
- utiliser `--profile-override` si la classification se trompe ;
- traiter `unknown_generic` comme un signal de vigilance ;
- conserver les ground truths séparés dans un dossier explicite ;
- ne pas modifier les prompts dans le code, mais dans les fichiers YAML.

## 15. Dépannage

### 15.1 Aucun fichier dans `compiled`

Vérifier :

- que `chunk` a été exécuté ;
- que `data/chunks` contient des fichiers ;
- que la tâche choisie existe ;
- que le backend est accessible.

### 15.2 Les ground truths sont compilés par erreur

Vérifier le chemin du fichier :

- il doit contenir `ground_truth`, `ground-truth` ou `groundtruth`.

### 15.3 Un CSV FAQ est mal classé

Utiliser :

```powershell
python -m app.main classify --profile-override faq_spreadsheet
```

### 15.4 Erreur avec Excel ou PowerPoint

Vérifier que les dépendances sont bien installées :

```powershell
pip install -e .[dev]
```

### 15.5 Sortie invalide du LLM

Consulter :

- `data/compiled/<task>`
- `data/validated/<task>`
- `data/reports/warnings_report.json`

Le pipeline tente déjà une réparation, mais une sortie invalide n'est pas consolidée silencieusement.

## 16. Commandes les plus utiles

```powershell
python -m app.main ingest --input .\data\raw
python -m app.main normalize
python -m app.main classify
python -m app.main classify --profile-override faq_spreadsheet
python -m app.main chunk
python -m app.main compile --task faq_extraction --backend mock
python -m app.main compile --task faq_extraction --backend ollama --limit 10
python -m app.main consolidate --task faq_extraction
python -m app.main export --task faq_extraction --format markdown
python -m app.main export --task faq_extraction --format faq_markdown
python -m app.main run --input .\data\raw --task faq_extraction --backend mock
```
