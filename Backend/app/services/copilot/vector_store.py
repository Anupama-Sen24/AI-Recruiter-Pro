import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from loguru import logger

from app.models.candidate import Candidate
from app.models.resume import Resume
from app.models.skill import Skill
from app.models.candidate_skill import CandidateSkill

try:
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_core.documents import Document
    faiss_available = True
except (ImportError, ModuleNotFoundError) as e:
    faiss_available = False
    FAISS = None
    HuggingFaceEmbeddings = None
    Document = None
    logger.warning(f"FAISS/LangChain not available — VectorStore is disabled: {e}")

class VectorStoreService:
    def __init__(self):
        # Defer embedding model loading until first use to avoid slow startup
        self._embeddings = None
        self.vector_store = None

    @property
    def embeddings(self):
        if self._embeddings is None and faiss_available:
            # Lazy-load: only create when first needed
            self._embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        return self._embeddings

    async def initialize_index(self, db: AsyncSession):
        """Builds an in-memory FAISS index of all candidates for semantic search."""
        if not faiss_available:
            logger.warning("FAISS not available — skipping vector store initialization.")
            return

        logger.info("Initializing FAISS Vector Store with Candidate data...")

        # Load Candidates with their resumes and skills
        stmt = select(Candidate).options(
            selectinload(Candidate.resumes),
            selectinload(Candidate.skills).selectinload(CandidateSkill.skill)
        )
        res = await db.execute(stmt)
        candidates = res.scalars().all()

        documents = []
        for cand in candidates:
            # Construct a rich text representation of the candidate
            text_parts = [f"Candidate ID: {cand.id}"]
            text_parts.append(f"Name: {cand.first_name} {cand.last_name}")

            # Skills
            skills = [cs.skill.name for cs in cand.skills]
            if skills:
                text_parts.append(f"Skills: {', '.join(skills)}")

            # Experience/Education from Resume summary if available
            if cand.resumes:
                resume = cand.resumes[0]
                if resume.summary:
                    text_parts.append(f"Summary: {resume.summary.summary_text}")
                elif resume.parsed_data:
                    # Inject basic parsed info
                    pd = resume.parsed_data
                    if "experience" in pd:
                        exp_str = ", ".join([e.get("title", "") for e in pd["experience"]])
                        text_parts.append(f"Experience: {exp_str}")

            doc_content = "\n".join(text_parts)

            # Add to documents
            doc = Document(
                page_content=doc_content,
                metadata={"candidate_id": str(cand.id), "name": f"{cand.first_name} {cand.last_name}"}
            )
            documents.append(doc)

        if documents:
            self.vector_store = FAISS.from_documents(documents, self.embeddings)
            logger.info(f"FAISS index built with {len(documents)} candidates.")
        else:
            logger.warning("No candidates found to build FAISS index.")
            # Initialize empty store with dummy doc to prevent crash
            dummy = Document(page_content="empty", metadata={"candidate_id": "none"})
            self.vector_store = FAISS.from_documents([dummy], self.embeddings)

    def get_retriever(self):
        if not faiss_available:
            raise RuntimeError("FAISS is not installed — VectorStore is unavailable.")
        if not self.vector_store:
            raise RuntimeError("Vector Store not initialized. Call initialize_index first.")
        # Retrieve top 5 most relevant candidates
        return self.vector_store.as_retriever(search_kwargs={"k": 5})

vector_store_manager = VectorStoreService()
