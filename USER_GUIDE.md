# Guide Utilisateur

## 1. Objectif du projet

`Knowledge Compiler` est un compilateur batch de connaissance.

Il prend un corpus local de documents, le transforme en texte exploitable, le structure avec un backend LLM, valide les sorties, conserve les artefacts intermédiaires et produit des exports réutilisables pour :

- un wiki Markdown ;
- une FAQ Markdown ;
- des JSON consolidés ;
- des sorties entités / relations ;
- des résumés de corpus.

Le projet n'est pas un chatbot.  
La vérité reste dans les documents sources.

## 2. Ce que fait le pipeline

Le pipeline suit cette chaîne :

1. `ingest`
   Lit les fichiers du corpus et les convertit en objets `Document`.
2. `normalize`
   Nettoie le texte pour le rendre homogène et exploitable.
3. `classify`
   Attribue un profil de source au document.
4. `chunk`
   Découpe le document en unités sémantiques.
5. `compile`
   Sélectionne un prompt pack, appelle le backend LLM, parse la réponse, valide la structure et tente une réparation si nécessaire.
6. `consolidate`
   Regroupe les résultats valides au niveau document et corpus.
7. `export`
   Produit des formats lisibles pour usage humain ou intégration légère.

## 3. Formats supportés

Entrées :

- `.txt`
- `.md`
- `.html`
- `.pdf`

Profils de source :

- `policy_pdf`
- `faq_html`
- `meeting_transcript`
- `markdown_note`
- `unknown_generic`

Tâches :

- `faq_extraction`
- `rules_extraction`
- `concept_extraction`
- `entity_relation_extraction`
- `meeting_extraction`

## 4. Installation

### 4.1 Prérequis

- Python `3.9+`
- accès local au projet
- optionnel :
  - un serveur Ollama pour le backend `ollama`
  - un endpoint compatible OpenAI pour le backend `openai`

### 4.2 Création d'environnement

Sous PowerShell :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

### 4.3 Vérification rapide

```powershell
python -m app.main --help
```

## 5. Préparer le corpus

Déposer les fichiers source dans :

`data/raw/`

Exemples :

- `data/raw/policy.txt`
- `data/raw/faq.html`
- `data/raw/meeting.md`
- `data/raw/procedure.pdf`

Conseils :

- éviter les documents corrompus ou scannés sans texte extractible ;
- garder des fichiers nommés clairement ;
- commencer avec un petit corpus pour valider le flux.

## 6. Structure des dossiers de sortie

Le pipeline écrit à chaque étape sur disque :

- `data/ingested`
  Contient les documents bruts convertis en JSON.
- `data/normalized`
  Contient le texte nettoyé et les sections détectées.
- `data/chunks`
  Contient le découpage sémantique des documents.
- `data/compiled/<task>`
  Contient les artefacts complets de compilation chunk par chunk.
- `data/validated/<task>`
  Contient le statut de validation et la sortie finale retenue.
- `data/consolidated/<task>`
  Contient la consolidation au niveau document et corpus.
- `data/exports/<task>/<format>`
  Contient les exports finaux lisibles.
- `data/reports`
  Contient les rapports d'exécution et d'avertissements.

## 7. Utilisation pas à pas

### 7.1 Étape 1 : ingestion

Commande :

```powershell
python -m app.main ingest --input .\data\raw
```

Ce qui se passe :

- le système parcourt le répertoire d'entrée ;
- il choisit un loader selon l'extension ;
- il lit le contenu dans un objet `Document` ;
- il écrit un JSON par document dans `data/ingested`.

À vérifier :

- les fichiers JSON existent ;
- `source_type`, `source_path` et `raw_text` sont présents.

### 7.2 Étape 2 : normalisation

Commande :

```powershell
python -m app.main normalize
```

Ce qui se passe :

- les fichiers ingérés sont relus ;
- le texte est nettoyé ;
- pour HTML, les balises inutiles sont retirées ;
- pour PDF, certaines lignes répétées peuvent être filtrées ;
- les sections sont détectées ;
- le résultat est écrit dans `data/normalized`.

À vérifier :

- `normalized_text` est plus propre que `raw_text` ;
- `sections` contient une structure lisible ;
- `metadata.source_type` est conservé.

### 7.3 Étape 3 : classification

Commande :

```powershell
python -m app.main classify
```

Override manuel possible :

```powershell
python -m app.main classify --profile-override meeting_transcript
```

Ce qui se passe :

- le système lit le texte normalisé ;
- il détecte des signaux de transcript, FAQ, policy ou markdown ;
- il assigne un `profile_id` ;
- il réécrit le JSON normalisé avec ce profil.

Pourquoi c'est important :

- le profil choisit le chunking ;
- le profil choisit les prompt packs par défaut ;
- le profil choisit les schémas par tâche.

### 7.4 Étape 4 : chunking

Commande :

```powershell
python -m app.main chunk
```

Ce qui se passe :

- le système charge chaque document normalisé ;
- il lit la stratégie de chunking depuis le profil ;
- il crée des `Chunk` avec `chunk_id`, `doc_id`, `profile_id`, position et texte ;
- il écrit le résultat dans `data/chunks`.

À vérifier :

- les chunks ne sont ni trop vides ni trop longs ;
- les positions sont cohérentes ;
- les sections sont bien reflétées.

### 7.5 Étape 5 : compilation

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

Options utiles :

- `--prompt-pack`
- `--doc-id`
- `--limit`
- `--dry-run`

Exemples :

```powershell
python -m app.main compile --task rules_extraction --backend ollama --limit 10
python -m app.main compile --task concept_extraction --backend openai --doc-id notes-123456789abc
python -m app.main compile --task faq_extraction --backend mock --dry-run
```

Ce qui se passe précisément :

1. le système charge les chunks ;
2. il récupère le profil du document ;
3. il choisit le prompt pack adapté ;
4. il rend le `system_prompt` et le `user_prompt` avec les métadonnées du chunk ;
5. il appelle le backend LLM ;
6. il tente de parser la réponse en JSON ;
7. il valide la sortie avec le schéma pydantic associé ;
8. en cas d'échec, il tente une réparation JSON ;
9. il écrit :
   - le prompt rendu ;
   - la réponse brute ;
   - la sortie parsée ;
   - la sortie réparée si applicable ;
   - le statut de validation.

Où regarder :

- `data/compiled/<task>`
- `data/validated/<task>`
- `data/reports/compilation_report.json`
- `data/reports/warnings_report.json`

### 7.6 Étape 6 : consolidation

Commande :

```powershell
python -m app.main consolidate --task faq_extraction
```

Ce qui se passe :

- seuls les résultats validés sont pris ;
- les artefacts d'un même document sont regroupés ;
- les listes sont dédupliquées ;
- un résumé corpus est produit.

Résultat :

- un fichier consolidé par document ;
- `corpus_summary.json`.

### 7.7 Étape 7 : export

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

Ce qui se passe :

- le système lit les sorties consolidées ;
- il transforme le contenu dans le format demandé ;
- il écrit les fichiers finaux dans `data/exports/<task>/<format>`.

## 8. Exécution de bout en bout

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

- `run` ne lance pas automatiquement `export` ;
- il faut lancer `export` ensuite selon le format voulu.

## 9. Backends LLM

### 9.1 Backend `mock`

Usage :

```powershell
python -m app.main compile --task faq_extraction --backend mock
```

Cas d'usage :

- test de pipeline ;
- validation du stockage ;
- développement sans LLM externe.

### 9.2 Backend `ollama`

Variables possibles :

```powershell
$env:OLLAMA_BASE_URL="http://localhost:11434"
$env:OLLAMA_MODEL="llama3.1"
```

Puis :

```powershell
python -m app.main compile --task faq_extraction --backend ollama
```

### 9.3 Backend `openai`

Variables possibles :

```powershell
$env:OPENAI_API_KEY="your_api_key"
$env:OPENAI_BASE_URL="https://api.openai.com/v1"
$env:OPENAI_MODEL="gpt-4o-mini"
```

Puis :

```powershell
python -m app.main compile --task faq_extraction --backend openai
```

## 10. Choisir la bonne tâche

Utiliser :

- `faq_extraction`
  Pour construire des questions / réponses, règles, exceptions et concepts.
- `rules_extraction`
  Pour extraire principalement obligations, interdictions et exceptions.
- `concept_extraction`
  Pour bâtir une base de notions et définitions.
- `entity_relation_extraction`
  Pour construire des graphes légers d'entités et relations.
- `meeting_extraction`
  Pour extraire résumés, décisions, actions, participants et risques.

## 11. Comment lire les artefacts

### 11.1 Dans `compiled`

Chaque fichier contient notamment :

- `chunk_id`
- `doc_id`
- `task`
- `profile_id`
- `prompt_pack_id`
- `schema_name`
- `rendered_prompt`
- `raw_response_text`
- `parsed_output`
- `repaired_output`
- `validation_passed`
- `warnings`

### 11.2 Dans `validated`

Chaque fichier contient :

- le statut final de validation ;
- la sortie retenue ;
- les avertissements associés.

### 11.3 Dans `consolidated`

Chaque fichier rassemble tous les chunks valides d'un document pour une tâche donnée.

## 12. Prompt packs et profils

Le comportement du système repose sur trois couches configurables :

- `profiles/*.yaml`
  Définissent les profils de source, les stratégies de chunking et les prompt packs par défaut.
- `prompts/**/*.yaml`
  Définissent les prompts utilisés pour chaque tâche et profil.
- `schemas/*.json`
  Définissent les structures de sortie attendues.

Conséquence pratique :

- on peut changer un prompt pack sans modifier le code ;
- on peut ajouter un nouveau profil ;
- on peut faire évoluer un schéma de sortie de manière explicite.

## 13. Exemple de session complète

### 13.1 Déposer les fichiers

Mettre les sources dans `data/raw`.

### 13.2 Compiler une FAQ wiki

```powershell
python -m app.main ingest --input .\data\raw
python -m app.main normalize
python -m app.main classify
python -m app.main chunk
python -m app.main compile --task faq_extraction --backend ollama
python -m app.main consolidate --task faq_extraction
python -m app.main export --task faq_extraction --format markdown
python -m app.main export --task faq_extraction --format faq_markdown
```

### 13.3 Résultat attendu

- artefacts intermédiaires sur disque ;
- rapport de compilation ;
- wiki Markdown ;
- FAQ Markdown ;
- JSON consolidés.

## 14. Dépannage

### 14.1 Aucune sortie dans `compiled`

Vérifier :

- que `chunk` a bien été exécuté ;
- que `data/chunks` contient des fichiers ;
- que la tâche demandée existe ;
- que le backend est joignable.

### 14.2 Erreurs de backend

Vérifier :

- les variables d'environnement ;
- l'URL du backend ;
- le nom du modèle ;
- la disponibilité réseau locale vers Ollama ou l'endpoint OpenAI.

### 14.3 Profil mal choisi

Utiliser :

```powershell
python -m app.main classify --profile-override unknown_generic
```

ou un autre profil explicite.

### 14.4 Sorties invalides

Consulter :

- `data/compiled/<task>`
- `data/validated/<task>`
- `data/reports/warnings_report.json`

Le système tente déjà une réparation, mais une sortie invalide n'est pas consolidée silencieusement.

## 15. Bonnes pratiques d'utilisation

- commencer avec `mock` pour vérifier la chaîne de traitement ;
- tester sur 2 ou 3 documents avant un corpus plus large ;
- inspecter les chunks avant de juger la qualité du LLM ;
- ajuster les prompt packs avant de modifier la logique applicative ;
- traiter le profil `unknown_generic` comme un signal de vigilance ;
- conserver les documents source comme référence finale.

## 16. Commandes les plus utiles

```powershell
python -m app.main ingest --input .\data\raw
python -m app.main normalize
python -m app.main classify
python -m app.main classify --profile-override policy_pdf
python -m app.main chunk
python -m app.main compile --task faq_extraction --backend mock
python -m app.main compile --task rules_extraction --backend ollama --limit 20
python -m app.main consolidate --task faq_extraction
python -m app.main export --task faq_extraction --format markdown
python -m app.main run --input .\data\raw --task faq_extraction --backend mock
```
<<<<<<< HEAD

## 17. Extensions d'entree

Le projet prend maintenant aussi en charge :

- `.csv`
- `.xlsx`
- `.pptx`
- `.json` pour certains fichiers de ground truth

### 17.1 FAQ tabulaires

Les fichiers `csv` et `xlsx` sont convertis en texte structure ligne par ligne.

Exemple de rendu interne :

```text
Row 1
question: How do I reset my password?
answer: Use the reset link.
category: account
```

Les fichiers FAQ tabulaires peuvent etre classes dans le profil `faq_spreadsheet`.

### 17.2 Presentations PowerPoint

Les fichiers `pptx` sont ingeres slide par slide.
Le texte de chaque forme textuelle est concatene dans le `raw_text`.

Exemple de rendu interne :

```text
Slide 1
Project Overview
Migration Plan

Slide 2
Decision
Move rollout to May
```

### 17.3 Ground truths

Les fichiers de reference peuvent etre places dans un chemin contenant :

- `ground_truth`
- `ground-truth`
- `groundtruth`

Exemples :

- `data/raw/ground_truths/faq_ground_truth.json`
- `data/raw/ground_truths/faq_ground_truth.csv`
- `data/raw/test_groundtruth.xlsx`

Comportement :

- le document est ingere ;
- il est normalise ;
- il est marque avec `metadata.document_role = "ground_truth"` ;
- il est classe en `ground_truth_reference` ;
- il est exclu du `chunk` et du `compile`.

Cela permet de preparer une future couche d'evaluation sans melanger les verites terrain avec les documents source a compiler.
=======
>>>>>>> dc84142fdeaab8d96cdc1a97f1e93c40717c05df
