"""
Skill Taxonomy Dictionary.

A comprehensive, categorized dictionary of technical and soft skills used by
the Skill Extraction Engine. Skills are organized into 7 canonical categories.

Each category maps to a set of lowercase skill names. The engine performs
case-insensitive matching against this dictionary to classify extracted skills.

This module is designed to be extended — add new skills by appending to
the relevant category set. The dictionary is loaded once at import time
and shared across requests.
"""

SKILL_TAXONOMY: dict[str, set[str]] = {

    # ─── Programming Languages ──────────────────────────────────────────
    "programming_languages": {
        "python", "java", "javascript", "typescript", "c", "c++", "c#",
        "go", "golang", "rust", "ruby", "php", "swift", "kotlin", "scala",
        "r", "matlab", "perl", "lua", "dart", "elixir", "haskell",
        "clojure", "groovy", "objective-c", "assembly", "fortran",
        "cobol", "erlang", "f#", "julia", "zig", "nim", "crystal",
        "bash", "shell", "powershell", "sql", "plsql", "pl/sql",
        "tsql", "t-sql", "vba", "vb.net", "visual basic", "apex",
        "solidity", "move", "cairo",
    },

    # ─── Frameworks & Libraries ─────────────────────────────────────────
    "frameworks": {
        # Python
        "django", "flask", "fastapi", "tornado", "pyramid", "starlette",
        "celery", "sqlalchemy", "pydantic", "alembic",
        # JavaScript / TypeScript
        "react", "react.js", "reactjs", "angular", "angularjs", "vue",
        "vue.js", "vuejs", "next.js", "nextjs", "nuxt.js", "nuxtjs",
        "svelte", "sveltekit", "express", "express.js", "expressjs",
        "nest.js", "nestjs", "gatsby", "remix",
        # Java / JVM
        "spring", "spring boot", "springboot", "hibernate", "struts",
        "micronaut", "quarkus", "vertx", "vert.x",
        # .NET
        ".net", "asp.net", "blazor", "entity framework", "ef core",
        # Mobile
        "react native", "flutter", "swiftui", "jetpack compose",
        "xamarin", "ionic",
        # Frontend
        "tailwindcss", "tailwind css", "bootstrap", "material ui",
        "chakra ui", "ant design", "jquery", "htmx",
        # Testing
        "pytest", "jest", "mocha", "cypress", "selenium", "playwright",
        "junit", "testng", "rspec",
        # Data / ML
        "pandas", "numpy", "scipy", "scikit-learn", "sklearn",
        "matplotlib", "seaborn", "plotly",
        # DevOps / Infra
        "terraform", "ansible", "puppet", "chef", "pulumi",
        # Others
        "graphql", "grpc", "protobuf", "rabbitmq", "kafka",
        "redis", "socket.io", "websockets",
    },

    # ─── Databases ──────────────────────────────────────────────────────
    "databases": {
        "postgresql", "postgres", "mysql", "mariadb", "sqlite",
        "oracle", "oracle db", "sql server", "mssql", "microsoft sql server",
        "mongodb", "dynamodb", "cassandra", "couchdb", "couchbase",
        "neo4j", "arangodb", "redis", "memcached", "elasticsearch",
        "opensearch", "influxdb", "timescaledb", "clickhouse",
        "cockroachdb", "firebase", "firestore", "supabase",
        "snowflake", "bigquery", "redshift", "databricks",
        "pinecone", "weaviate", "milvus", "qdrant", "chroma",
        "faiss", "pgvector",
    },

    # ─── Cloud & DevOps ─────────────────────────────────────────────────
    "cloud_technologies": {
        # AWS
        "aws", "amazon web services", "ec2", "s3", "lambda", "ecs",
        "eks", "fargate", "sagemaker", "cloudformation", "cloudwatch",
        "api gateway", "sns", "sqs", "rds", "aurora",
        "kinesis", "step functions", "codepipeline", "codecommit",
        # Azure
        "azure", "microsoft azure", "azure devops", "azure functions",
        "azure kubernetes service", "aks", "azure blob storage",
        "azure sql", "cosmos db", "azure pipelines",
        # GCP
        "gcp", "google cloud", "google cloud platform", "cloud run",
        "cloud functions", "gke", "cloud storage", "vertex ai",
        "bigquery", "pub/sub",
        # Containerization / Orchestration
        "docker", "kubernetes", "k8s", "helm", "istio", "openshift",
        "podman", "docker compose", "docker swarm",
        # CI/CD
        "jenkins", "github actions", "gitlab ci", "circleci",
        "travis ci", "argo cd", "tekton", "buildkite",
        # Monitoring / Observability
        "prometheus", "grafana", "datadog", "new relic", "splunk",
        "elk stack", "logstash", "kibana", "jaeger", "opentelemetry",
        # Networking / Security
        "nginx", "apache", "haproxy", "cloudflare", "vault",
        "hashicorp vault",
        # IaC / Config
        "terraform", "ansible", "puppet", "chef", "pulumi",
        "vagrant",
        # Version control
        "git", "github", "gitlab", "bitbucket", "svn",
    },

    # ─── AI / ML / Data Science ─────────────────────────────────────────
    "ai_ml": {
        # Core ML
        "machine learning", "deep learning", "neural networks",
        "supervised learning", "unsupervised learning",
        "reinforcement learning", "transfer learning",
        "ensemble methods", "feature engineering",
        # NLP
        "natural language processing", "nlp", "text mining",
        "sentiment analysis", "named entity recognition", "ner",
        "text classification", "language modeling",
        "large language models", "llm", "llms",
        "transformers", "attention mechanism",
        "bert", "gpt", "gpt-3", "gpt-4", "chatgpt",
        "llama", "mistral", "claude", "gemini",
        "rag", "retrieval augmented generation",
        "langchain", "llamaindex", "llama index",
        "prompt engineering", "fine-tuning", "rlhf",
        "hugging face", "huggingface",
        "tokenization", "word embeddings", "word2vec",
        "spacy", "nltk",
        # Computer Vision
        "computer vision", "image classification",
        "object detection", "image segmentation",
        "yolo", "opencv", "pillow",
        # Frameworks
        "tensorflow", "pytorch", "keras", "jax", "mxnet",
        "xgboost", "lightgbm", "catboost",
        "scikit-learn", "sklearn",
        # MLOps
        "mlflow", "kubeflow", "mlops", "dvc",
        "model serving", "model deployment",
        "weights and biases", "wandb",
        "feature store", "model registry",
        # Data Engineering
        "data engineering", "etl", "data pipeline",
        "apache spark", "spark", "pyspark",
        "apache airflow", "airflow",
        "apache beam", "dbt",
        "data warehousing", "data lake",
        "hadoop", "hive", "presto", "trino",
        # Generative AI
        "generative ai", "stable diffusion", "midjourney",
        "diffusion models", "gan", "gans",
        "variational autoencoder", "vae",
        "openai api", "anthropic api",
        # Math / Stats
        "statistics", "linear algebra", "probability",
        "bayesian inference", "hypothesis testing",
        "a/b testing", "time series analysis",
    },

    # ─── Tools & Platforms ──────────────────────────────────────────────
    "tools": {
        # IDEs
        "vs code", "vscode", "visual studio code", "visual studio",
        "intellij", "pycharm", "webstorm", "eclipse", "neovim", "vim",
        "emacs", "sublime text", "atom", "xcode", "android studio",
        # Design
        "figma", "sketch", "adobe xd", "invision", "photoshop",
        "illustrator", "canva", "miro", "lucidchart",
        # Project Management
        "jira", "confluence", "trello", "asana", "notion",
        "linear", "monday.com", "clickup", "basecamp",
        # Communication
        "slack", "microsoft teams", "zoom", "discord",
        # API / Testing
        "postman", "insomnia", "swagger", "openapi",
        "soapui", "charles proxy", "fiddler",
        # Documentation
        "markdown", "latex", "sphinx", "mkdocs",
        "storybook", "docusaurus",
        # Data / BI
        "tableau", "power bi", "looker", "metabase",
        "jupyter", "jupyter notebook", "google colab",
        "excel", "google sheets",
        # OS / Shell
        "linux", "ubuntu", "centos", "macos", "windows",
        "wsl", "tmux", "zsh",
        # Package managers / Build
        "npm", "yarn", "pnpm", "pip", "poetry", "uv",
        "conda", "maven", "gradle", "cmake", "make",
        "webpack", "vite", "rollup", "esbuild", "turbopack",
    },

    # ─── Soft Skills ────────────────────────────────────────────────────
    "soft_skills": {
        "leadership", "team leadership", "communication",
        "verbal communication", "written communication",
        "problem solving", "problem-solving",
        "critical thinking", "analytical thinking",
        "teamwork", "collaboration", "cross-functional collaboration",
        "time management", "project management", "agile",
        "scrum", "kanban", "sprint planning",
        "mentoring", "coaching", "public speaking",
        "presentation skills", "conflict resolution",
        "negotiation", "decision making", "decision-making",
        "adaptability", "creativity", "innovation",
        "attention to detail", "strategic thinking",
        "stakeholder management", "client management",
        "customer focus", "empathy", "emotional intelligence",
        "work ethic", "self-motivation", "initiative",
        "multitasking", "delegation", "accountability",
        "continuous learning", "growth mindset",
    },
}


# ---------------------------------------------------------------------------
# Precomputed reverse lookup: skill_name -> category
# ---------------------------------------------------------------------------
SKILL_TO_CATEGORY: dict[str, str] = {}
for _category, _skills in SKILL_TAXONOMY.items():
    for _skill in _skills:
        SKILL_TO_CATEGORY[_skill.lower()] = _category


def get_all_skill_names() -> set[str]:
    """Return a flat set of every known skill name (lowercased)."""
    return set(SKILL_TO_CATEGORY.keys())


def get_category(skill_name: str) -> str:
    """
    Look up the category for a given skill name.
    Returns 'uncategorized' if the skill is not in the taxonomy.
    """
    return SKILL_TO_CATEGORY.get(skill_name.lower().strip(), "uncategorized")
