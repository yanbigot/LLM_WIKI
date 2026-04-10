# Brief Codex — Knowledge Structuring Batch Compiler (V2)

## 1. But

Construire un outil local en Python qui compile un corpus documentaire en artefacts de connaissance structurés, inspectables et réutilisables.

Le système doit :

- ingérer des documents hétérogènes ;
- identifier ou accepter un profil de source ;
- appliquer une chaîne de structuration sémantique batch ;
- utiliser des prompt packs visibles et versionnés ;
- produire des sorties typées et validées ;
- conserver tous les artefacts intermédiaires ;
- exporter des formats exploitables par un wiki, une FAQ, un moteur de recherche ou un RAG léger.

Le système n’est pas un chatbot.  
Le système est un compilateur batch de connaissance.

---

## 2. Exigences de conception

### 2.1 Exigences fonctionnelles

Le système doit permettre de :

1. charger un corpus depuis un répertoire ;
2. convertir les fichiers dans un format texte normalisé ;
3. classifier chaque document selon une typologie de source ;
4. découper les documents en unités sémantiques ;
5. sélectionner un prompt pack adapté au profil de source et à la tâche ;
6. appeler un backend LLM local ou distant ;
7. parser la sortie dans un schéma strict ;
8. valider et réparer la sortie si nécessaire ;
9. consolider les résultats au niveau document et corpus ;
10. exporter les résultats dans plusieurs formats lisibles.

### 2.2 Exigences non fonctionnelles

- code clair, modulaire et testable ;
- prompts externes au code ;
- fichiers intermédiaires inspectables ;
- erreurs explicites ;
- fonctionnement possible sur petits corpus ;
- faible dépendance à des frameworks lourds ;
- design extensible.

### 2.3 Principes de vérité

- Le LLM n’est pas la source de vérité.
- Les documents sources restent la source de vérité.
- Les artefacts compilés sont des vues structurées des sources.
- Chaque artefact doit conserver un lien vers sa provenance.

---

## 3. Périmètre V1

### 3.1 Formats d’entrée

- `.txt`
- `.md`
- `.html`
- `.pdf`

### 3.2 Profils de source à supporter

- `policy_pdf`
- `faq_html`
- `meeting_transcript`
- `markdown_note`
- `unknown_generic`

### 3.3 Tâches à supporter

- `faq_extraction`
- `rules_extraction`
- `concept_extraction`
- `entity_relation_extraction`
- `meeting_extraction`

### 3.4 Backends LLM à supporter

- backend compatible OpenAI API
- backend compatible Ollama API

### 3.5 Exports minimum

- JSON structuré
- Markdown wiki
- Markdown FAQ
- JSON entités/relations
- résumé corpus

---

## 4. Architecture cible

```text
raw files
→ ingest
→ normalize
→ classify source profile
→ chunk semantically
→ select prompt pack
→ compile with LLM
→ validate
→ repair if needed
→ consolidate
→ export
→ optional index
```

---

## 5. Structure du projet

```text
knowledge_compiler/
├── app/
│   ├── main.py
│   ├── cli.py
│   ├── config.py
│   ├── constants.py
│   ├── models/
│   │   ├── document.py
│   │   ├── chunk.py
│   │   ├── artifacts.py
│   │   ├── schemas.py
│   ├── registry/
│   │   ├── source_profiles.py
│   │   ├── prompt_packs.py
│   │   ├── schema_registry.py
│   ├── pipeline/
│   │   ├── ingest.py
│   │   ├── normalize.py
│   │   ├── classify.py
│   │   ├── chunk.py
│   │   ├── compile.py
│   │   ├── validate.py
│   │   ├── repair.py
│   │   ├── consolidate.py
│   │   ├── export.py
│   ├── llm/
│   │   ├── base.py
│   │   ├── openai_backend.py
│   │   ├── ollama_backend.py
│   ├── loaders/
│   │   ├── txt_loader.py
│   │   ├── md_loader.py
│   │   ├── html_loader.py
│   │   ├── pdf_loader.py
│   ├── normalizers/
│   │   ├── base.py
│   │   ├── generic.py
│   │   ├── html.py
│   │   ├── pdf.py
│   ├── chunkers/
│   │   ├── base.py
│   │   ├── section_chunker.py
│   │   ├── transcript_chunker.py
│   ├── exporters/
│   │   ├── json_exporter.py
│   │   ├── markdown_exporter.py
│   │   ├── faq_exporter.py
│   ├── utils/
│   │   ├── io.py
│   │   ├── text.py
│   │   ├── ids.py
│   │   ├── hash.py
│   │   ├── logging.py
│   │   ├── timestamps.py
├── prompts/
│   ├── faq/
│   ├── rules/
│   ├── concepts/
│   ├── entities/
│   ├── meetings/
├── profiles/
│   ├── policy_pdf.yaml
│   ├── faq_html.yaml
│   ├── meeting_transcript.yaml
│   ├── markdown_note.yaml
│   ├── unknown_generic.yaml
├── schemas/
│   ├── faq_schema.json
│   ├── rules_schema.json
│   ├── concepts_schema.json
│   ├── entity_relation_schema.json
│   ├── meeting_schema.json
├── data/
│   ├── raw/
│   ├── ingested/
│   ├── normalized/
│   ├── chunks/
│   ├── compiled/
│   ├── validated/
│   ├── consolidated/
│   ├── exports/
│   ├── reports/
├── tests/
├── README.md
├── pyproject.toml
```

---

## 6. Modèle de données

### 6.1 `Document`

```python
from pydantic import BaseModel
from typing import Any

class Document(BaseModel):
    doc_id: str
    source_path: str
    source_type: str
    title: str | None = None
    raw_text: str
    metadata: dict[str, Any] = {}
```

### 6.2 `NormalizedDocument`

```python
from pydantic import BaseModel
from typing import Any

class NormalizedDocument(BaseModel):
    doc_id: str
    profile_id: str | None = None
    title: str | None = None
    normalized_text: str
    sections: list[dict[str, Any]] = []
    metadata: dict[str, Any] = {}
```

### 6.3 `Chunk`

```python
from pydantic import BaseModel

class Chunk(BaseModel):
    chunk_id: str
    doc_id: str
    profile_id: str
    section_title: str | None = None
    text: str
    position: int
    token_estimate: int | None = None
```

### 6.4 `FAQItem`

```python
from pydantic import BaseModel

class FAQItem(BaseModel):
    question: str
    answer: str
```

### 6.5 `CompiledFAQArtifact`

```python
from pydantic import BaseModel

class CompiledFAQArtifact(BaseModel):
    chunk_id: str
    summary: str
    faq_items: list[FAQItem]
    rules: list[str] = []
    exceptions: list[str] = []
    concepts: list[str] = []
    source_quotes: list[str] = []
```

### 6.6 `Entity` et `Relation`

```python
from pydantic import BaseModel

class Entity(BaseModel):
    name: str
    type: str
    aliases: list[str] = []

class Relation(BaseModel):
    source: str
    target: str
    relation: str
```

### 6.7 `CompiledEntityArtifact`

```python
from pydantic import BaseModel

class CompiledEntityArtifact(BaseModel):
    chunk_id: str
    entities: list[Entity]
    relations: list[Relation]
```

### 6.8 `CompilationResult`

```python
from pydantic import BaseModel
from typing import Any

class CompilationResult(BaseModel):
    chunk_id: str
    task: str
    profile_id: str
    prompt_pack_id: str
    model_name: str
    raw_response_text: str
    parsed_output: dict[str, Any]
    validation_passed: bool
    warnings: list[str] = []
```

---

## 7. Interfaces centrales

## 7.1 Loader interface

```python
from abc import ABC, abstractmethod
from pathlib import Path
from app.models.document import Document

class BaseLoader(ABC):
    @abstractmethod
    def supports(self, path: Path) -> bool:
        ...

    @abstractmethod
    def load(self, path: Path) -> Document:
        ...
```

## 7.2 Normalizer interface

```python
from abc import ABC, abstractmethod
from app.models.document import Document
from app.models.document import NormalizedDocument

class BaseNormalizer(ABC):
    @abstractmethod
    def normalize(self, document: Document) -> NormalizedDocument:
        ...
```

## 7.3 Chunker interface

```python
from abc import ABC, abstractmethod
from app.models.document import NormalizedDocument
from app.models.chunk import Chunk

class BaseChunker(ABC):
    @abstractmethod
    def chunk(self, document: NormalizedDocument) -> list[Chunk]:
        ...
```

## 7.4 LLM backend interface

```python
from abc import ABC, abstractmethod
from typing import Any

class LLMBackend(ABC):
    @abstractmethod
    def generate(self, *, system_prompt: str, user_prompt: str, options: dict[str, Any]) -> str:
        ...
```

## 7.5 Validator interface

```python
from abc import ABC, abstractmethod
from typing import Any

class BaseValidator(ABC):
    @abstractmethod
    def validate(self, data: dict[str, Any]) -> tuple[bool, list[str]]:
        ...
```

---

## 8. Registres configurables

## 8.1 Source profile format

Fichier YAML exemple : `profiles/policy_pdf.yaml`

```yaml
id: policy_pdf
description: PDF procédural ou normatif avec règles et exceptions
input_formats:
  - pdf
normalization_rules:
  strip_repeated_headers: true
  strip_repeated_footers: true
  collapse_whitespace: true
chunking_strategy:
  type: section_chunker
  max_words: 450
  min_words: 120
default_prompt_packs:
  faq_extraction: faq_policy_v1
  rules_extraction: rules_policy_v1
  concept_extraction: concepts_policy_v1
  entity_relation_extraction: entities_policy_v1
default_schema_by_task:
  faq_extraction: faq_schema
  rules_extraction: rules_schema
  concept_extraction: concepts_schema
  entity_relation_extraction: entity_relation_schema
postprocessors:
  - strip_empty_items
  - dedupe_lists
```

## 8.2 Prompt pack format

Fichier YAML exemple : `prompts/faq/faq_policy_v1.yaml`

```yaml
id: faq_policy_v1
task: faq_extraction
profile: policy_pdf
version: 1
model_hint:
  temperature: 0.1
  top_p: 1.0
system_prompt: |
  Tu es un expert en structuration de connaissances documentaires.
  Tu transformes un texte normatif en FAQ, règles et exceptions.
  Tu n'inventes rien.
  Tu utilises uniquement le texte fourni.
  Tu produis une sortie JSON valide respectant strictement le schéma attendu.
user_template: |
  Analyse le texte ci-dessous.

  Métadonnées :
  - Titre: {title}
  - Profil: {profile_id}
  - Section: {section_title}
  - Position: {position}

  Tâche :
  1. Résume le contenu en 1 à 3 phrases.
  2. Génère 2 à 5 questions fréquentes réalistes.
  3. Donne leurs réponses.
  4. Extrais les règles explicites.
  5. Extrais les exceptions explicites.
  6. Liste les concepts clés.
  7. Cite 1 à 3 extraits courts du texte source si utiles.

  Texte :
  {chunk_text}
constraints:
  - No hallucination
  - Use source only
  - Valid JSON only
few_shots: []
output_schema: faq_schema
```

## 8.3 Schéma JSON exemple

Fichier `schemas/faq_schema.json`

```json
{
  "type": "object",
  "properties": {
    "summary": { "type": "string" },
    "faq_items": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "question": { "type": "string" },
          "answer": { "type": "string" }
        },
        "required": ["question", "answer"]
      }
    },
    "rules": {
      "type": "array",
      "items": { "type": "string" }
    },
    "exceptions": {
      "type": "array",
      "items": { "type": "string" }
    },
    "concepts": {
      "type": "array",
      "items": { "type": "string" }
    },
    "source_quotes": {
      "type": "array",
      "items": { "type": "string" }
    }
  },
  "required": ["summary", "faq_items", "rules", "exceptions", "concepts"]
}
```

---

## 9. Pseudo-code des pipelines

## 9.1 Ingestion

```python
from pathlib import Path
from app.loaders.txt_loader import TxtLoader
from app.loaders.md_loader import MarkdownLoader
from app.loaders.html_loader import HTMLLoader
from app.loaders.pdf_loader import PDFLoader

def ingest_directory(input_dir: Path, output_dir: Path) -> list[str]:
    loaders = [TxtLoader(), MarkdownLoader(), HTMLLoader(), PDFLoader()]
    created_ids = []

    for path in input_dir.rglob("*"):
        if not path.is_file():
            continue

        loader = next((ldr for ldr in loaders if ldr.supports(path)), None)
        if loader is None:
            continue

        doc = loader.load(path)
        save_json(output_dir / f"{doc.doc_id}.json", doc.model_dump())
        created_ids.append(doc.doc_id)

    return created_ids
```

## 9.2 Normalisation

```python
from app.models.document import Document
from app.normalizers.generic import GenericNormalizer
from app.normalizers.html import HTMLNormalizer
from app.normalizers.pdf import PDFNormalizer

def normalize_documents(ingested_dir, normalized_dir):
    for json_file in list_json_files(ingested_dir):
        doc = Document.model_validate(load_json(json_file))

        if doc.source_type == "html":
            normalizer = HTMLNormalizer()
        elif doc.source_type == "pdf":
            normalizer = PDFNormalizer()
        else:
            normalizer = GenericNormalizer()

        norm = normalizer.normalize(doc)
        save_json(normalized_dir / f"{norm.doc_id}.json", norm.model_dump())
```

## 9.3 Classification

```python
def classify_profile(normalized_doc) -> str:
    text = normalized_doc.normalized_text[:4000].lower()

    if looks_like_transcript(text):
        return "meeting_transcript"
    if normalized_doc.metadata.get("source_type") == "html":
        if has_faq_signals(text):
            return "faq_html"
    if normalized_doc.metadata.get("source_type") == "pdf":
        if has_policy_signals(text):
            return "policy_pdf"
    if normalized_doc.metadata.get("source_type") in ("md", "markdown"):
        return "markdown_note"
    return "unknown_generic"
```

## 9.4 Chunking

```python
def chunk_document(normalized_doc, profile):
    strategy = profile["chunking_strategy"]["type"]

    if strategy == "transcript_chunker":
        chunker = TranscriptChunker(max_words=350)
    else:
        chunker = SectionChunker(max_words=450, min_words=120)

    return chunker.chunk(normalized_doc)
```

## 9.5 Compilation

```python
def compile_chunk(chunk, task, profile, prompt_pack, schema_name, llm_backend):
    system_prompt = prompt_pack["system_prompt"]
    user_prompt = prompt_pack["user_template"].format(
        title=chunk.doc_id,
        profile_id=chunk.profile_id,
        section_title=chunk.section_title or "",
        position=chunk.position,
        chunk_text=chunk.text,
    )

    raw = llm_backend.generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        options=prompt_pack.get("model_hint", {}),
    )

    parsed = parse_json_response(raw)
    schema_model = get_schema_model(schema_name)

    try:
        validated = schema_model.model_validate(parsed)
        return CompilationResult(
            chunk_id=chunk.chunk_id,
            task=task,
            profile_id=chunk.profile_id,
            prompt_pack_id=prompt_pack["id"],
            model_name=llm_backend.__class__.__name__,
            raw_response_text=raw,
            parsed_output=validated.model_dump(),
            validation_passed=True,
            warnings=[],
        )
    except Exception as exc:
        return CompilationResult(
            chunk_id=chunk.chunk_id,
            task=task,
            profile_id=chunk.profile_id,
            prompt_pack_id=prompt_pack["id"],
            model_name=llm_backend.__class__.__name__,
            raw_response_text=raw,
            parsed_output=parsed if isinstance(parsed, dict) else {},
            validation_passed=False,
            warnings=[str(exc)],
        )
```

## 9.6 Réparation

```python
def repair_failed_result(result, schema_name, llm_backend):
    repair_system = (
        "Tu es un réparateur de JSON. "
        "Corrige la structure pour qu'elle respecte strictement le schéma demandé. "
        "N'invente pas d'information absente."
    )

    repair_user = f"""
    Schéma cible: {schema_name}

    JSON actuel:
    {result.parsed_output}

    Réécris uniquement un JSON valide.
    """

    raw = llm_backend.generate(
        system_prompt=repair_system,
        user_prompt=repair_user,
        options={"temperature": 0.0},
    )

    parsed = parse_json_response(raw)
    schema_model = get_schema_model(schema_name)
    validated = schema_model.model_validate(parsed)
    return validated
```

## 9.7 Consolidation document-level

```python
def consolidate_faq_artifacts(doc_id, artifacts):
    summary_parts = []
    faq_items = []
    rules = []
    exceptions = []
    concepts = []

    for artifact in artifacts:
        summary_parts.append(artifact["summary"])
        faq_items.extend(artifact["faq_items"])
        rules.extend(artifact.get("rules", []))
        exceptions.extend(artifact.get("exceptions", []))
        concepts.extend(artifact.get("concepts", []))

    return {
        "doc_id": doc_id,
        "summary": dedupe_strings(summary_parts),
        "faq_items": dedupe_faq_items(faq_items),
        "rules": dedupe_strings(rules),
        "exceptions": dedupe_strings(exceptions),
        "concepts": dedupe_strings(concepts),
    }
```

---

## 10. Comportement CLI attendu

## 10.1 Commandes

```bash
python -m app.main ingest --input ./data/raw
python -m app.main normalize
python -m app.main classify
python -m app.main chunk
python -m app.main compile --task faq_extraction --backend ollama
python -m app.main compile --task rules_extraction --backend openai
python -m app.main consolidate
python -m app.main export --format markdown
python -m app.main run --input ./data/raw --task faq_extraction --backend ollama
```

## 10.2 Arguments importants

- `--input`
- `--task`
- `--backend`
- `--profile-override`
- `--prompt-pack`
- `--doc-id`
- `--limit`
- `--dry-run`

---

## 11. Règles métier internes

### 11.1 Pas d’hallucination
Les prompts doivent toujours rappeler :
- utiliser uniquement le texte fourni ;
- ne pas inventer ;
- signaler l’absence d’information.

### 11.2 Traçabilité
Chaque artefact doit conserver :
- `doc_id`
- `chunk_id`
- `profile_id`
- `prompt_pack_id`
- `task`
- `model_name`

### 11.3 Validation stricte
Aucun export consolidé ne doit incorporer silencieusement une sortie invalide.

### 11.4 Stockage systématique
Pour chaque chunk traité, stocker :
- chunk brut ;
- prompt rendu ;
- réponse brute du modèle ;
- JSON parsé ;
- résultat de validation ;
- version réparée le cas échéant.

---

## 12. Rapports attendus

Le système doit générer au moins :

### 12.1 `compilation_report.json`
Contenu :
- nombre de documents ;
- nombre de chunks ;
- nombre de succès ;
- nombre d’échecs ;
- nombre de réparations ;
- temps par étape ;
- répartition par profil ;
- répartition par tâche.

### 12.2 `warnings_report.json`
Contenu :
- champs manquants ;
- sorties vides ;
- profils peu fiables ;
- chunks trop courts ou trop longs.

---

## 13. Tests minimaux à écrire

### 13.1 Unitaires
- chargement d’un fichier txt ;
- nettoyage HTML ;
- classification transcript ;
- chunking par sections ;
- validation FAQ ;
- réparation JSON invalide.

### 13.2 Intégration
- pipeline complet sur 2 ou 3 documents jouets ;
- export markdown final ;
- gestion d’un chunk invalide sans crash global.

---

## 14. Exemple de logique de routing par profil

```python
TASK_TO_PROFILE_PROMPT = {
    ("policy_pdf", "faq_extraction"): "faq_policy_v1",
    ("policy_pdf", "rules_extraction"): "rules_policy_v1",
    ("policy_pdf", "entity_relation_extraction"): "entities_policy_v1",
    ("faq_html", "faq_extraction"): "faq_html_v1",
    ("meeting_transcript", "meeting_extraction"): "meeting_transcript_v1",
    ("markdown_note", "concept_extraction"): "concept_markdown_v1",
}
```

Fallback :
- si couple inconnu, utiliser `unknown_generic`.

---

## 15. Exemple de `main.py`

```python
import argparse
from app.cli import (
    run_ingest,
    run_normalize,
    run_classify,
    run_chunk,
    run_compile,
    run_consolidate,
    run_export,
    run_end_to_end,
)

def build_parser():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    ingest = sub.add_parser("ingest")
    ingest.add_argument("--input", required=True)

    normalize = sub.add_parser("normalize")

    classify = sub.add_parser("classify")
    classify.add_argument("--profile-override", required=False)

    chunk = sub.add_parser("chunk")

    compile_cmd = sub.add_parser("compile")
    compile_cmd.add_argument("--task", required=True)
    compile_cmd.add_argument("--backend", required=True)
    compile_cmd.add_argument("--prompt-pack", required=False)

    consolidate = sub.add_parser("consolidate")

    export = sub.add_parser("export")
    export.add_argument("--format", required=True)

    run = sub.add_parser("run")
    run.add_argument("--input", required=True)
    run.add_argument("--task", required=True)
    run.add_argument("--backend", required=True)

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "ingest":
        run_ingest(args)
    elif args.command == "normalize":
        run_normalize(args)
    elif args.command == "classify":
        run_classify(args)
    elif args.command == "chunk":
        run_chunk(args)
    elif args.command == "compile":
        run_compile(args)
    elif args.command == "consolidate":
        run_consolidate(args)
    elif args.command == "export":
        run_export(args)
    elif args.command == "run":
        run_end_to_end(args)

if __name__ == "__main__":
    main()
```

---

## 16. Dépendances recommandées

Minimales et raisonnables :

- `pydantic`
- `pyyaml`
- `beautifulsoup4`
- `pypdf`
- `httpx`
- `pytest`

Éviter en V1 :
- frameworks agentiques lourds ;
- surcouche inutile type LangChain si non indispensable.

---

## 17. Points critiques à ne pas sous-estimer

### 17.1 Les prompts seuls ne suffisent pas
La robustesse vient aussi de :
- schémas stricts,
- validation,
- réparation,
- revue humaine,
- consolidation.

### 17.2 Le chunking est décisif
Un mauvais découpage détruit la qualité de structuration.

### 17.3 La classification de source est imparfaite
Toujours prévoir :
- un override manuel ;
- un profil générique.

### 17.4 L’export doit rester lisible
Le but n’est pas seulement de stocker du JSON, mais de produire une base compréhensible.

---

## 18. Définition de done pour la V1

Le projet est considéré comme terminé si :

1. on peut traiter un petit corpus local de documents mixtes ;
2. chaque étape écrit ses artefacts sur disque ;
3. on peut changer de prompt pack sans changer le code ;
4. les sorties sont typées et validées ;
5. on peut exporter un wiki markdown et un JSON consolidé ;
6. le pipeline survit à des erreurs partielles ;
7. un README explique comment lancer le pipeline.

---

## 19. Instruction finale à Codex

Implémente une base saine, lisible et modulaire pour un compilateur batch de connaissance.

Ne construis pas :
- un agent conversationnel,
- une usine à gaz,
- un système “magique”.

Construis :
- un pipeline inspectable,
- configurable par profils de sources,
- piloté par prompt packs externes,
- sécurisé par schémas et validation,
- prêt à servir de socle pour un wiki de connaissance ou un RAG léger.

La priorité n’est pas la sophistication maximale.  
La priorité est la clarté, la fiabilité et l’extensibilité.
