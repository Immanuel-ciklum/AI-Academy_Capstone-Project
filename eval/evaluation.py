"""
Evaluation framework for the TN Election Results - 2021 system.
Measures context precision, answer faithfulness, and overall effectiveness.
"""

import logging
import json
from typing import List, Dict, Any, Tuple
from datetime import datetime

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

from pipeline.agent import get_agent
from pipeline.config import MODEL_NAME, GOOGLE_API_KEY, TEMPERATURE

logger = logging.getLogger(__name__)


class EvaluationMetrics:
    """Evaluation metrics data class."""
    
    def __init__(self):
        self.context_precision_scores: List[float] = []
        self.faithfulness_scores: List[float] = []
        self.relevance_scores: List[float] = []
        self.overall_scores: List[float] = []
    
    def add_scores(self, context_precision: float, faithfulness: float, 
                   relevance: float, overall: float):
        """Add a set of evaluation scores."""
        self.context_precision_scores.append(context_precision)
        self.faithfulness_scores.append(faithfulness)
        self.relevance_scores.append(relevance)
        self.overall_scores.append(overall)
    
    def get_summary(self) -> Dict[str, float]:
        """Get summary statistics."""
        return {
            "avg_context_precision": sum(self.context_precision_scores) / len(self.context_precision_scores) if self.context_precision_scores else 0.0,
            "avg_faithfulness": sum(self.faithfulness_scores) / len(self.faithfulness_scores) if self.faithfulness_scores else 0.0,
            "avg_relevance": sum(self.relevance_scores) / len(self.relevance_scores) if self.relevance_scores else 0.0,
            "avg_overall": sum(self.overall_scores) / len(self.overall_scores) if self.overall_scores else 0.0,
            "num_questions": len(self.overall_scores),
        }


class Evaluator:
    """Evaluates the RAG system against a set of test questions."""
    
    # Sample evaluation questions (these would be based on the actual Election.pdf)
    TEST_QUESTIONS = [
        "What are the main polling methods described in the document?",
        "How do demographic shifts affect election outcomes?",
        "What demographic groups are discussed in the election analysis?",
        "What are the key differences between polling methods mentioned?",
        "How does the document characterize recent election trends?",
        "What statistical methods are used in the election analysis?",
        "What geographic regions are covered in the document?",
        "How are voter preferences analyzed across demographic lines?",
        "What are the limitations of the polling methods discussed?",
        "What does the document say about election participation rates?",
    ]
    
    def __init__(self):
        """Initialize the evaluator."""
        logger.info("Initializing Evaluator")
        
        self.agent = get_agent()
        self.llm = ChatGoogleGenerativeAI(
            model=MODEL_NAME,
            temperature=TEMPERATURE,
            google_api_key=GOOGLE_API_KEY,
        )
        self.metrics = EvaluationMetrics()
    
    def evaluate_context_precision(self, question: str, retrieved_chunks: List[Any]) -> float:
        """
        Evaluate context precision: Did we retrieve relevant chunks?
        
        Uses LLM-as-judge to evaluate relevance.
        
        Args:
            question: The evaluation question
            retrieved_chunks: Retrieved document chunks
            
        Returns:
            Precision score (0.0-1.0)
        """
        if not retrieved_chunks:
            return 0.0
        
        # Create evaluation prompt
        context_text = "\n".join([chunk.content[:200] for chunk in retrieved_chunks])
        
        eval_prompt = f"""
        Question: {question}
        
        Retrieved Context Chunks:
        {context_text}
        
        Evaluate how many of the retrieved chunks are relevant to answering the question.
        Respond with a JSON object:
        {{"precision_score": 0.0-1.0, "explanation": "brief explanation"}}
        """
        
        try:
            response = self.llm.invoke([
                SystemMessage(content="You are an expert evaluator. Respond only with valid JSON."),
                HumanMessage(content=eval_prompt)
            ])
            
            import json as json_module
            result = json_module.loads(response.content)
            return result.get("precision_score", 0.5)
        
        except Exception as e:
            logger.error(f"Error evaluating context precision: {e}")
            return 0.5
    
    def evaluate_faithfulness(self, question: str, context: str, answer: str) -> float:
        """
        Evaluate answer faithfulness: Is the answer grounded in retrieved context?
        
        Args:
            question: The evaluation question
            context: Retrieved context
            answer: Generated answer
            
        Returns:
            Faithfulness score (0.0-1.0)
        """
        eval_prompt = f"""
        Question: {question}
        
        Context:
        {context}
        
        Generated Answer:
        {answer}
        
        Evaluate whether the answer is grounded in the provided context.
        Check for:
        1. Direct citations or paraphrases from context
        2. No hallucinations or unsupported claims
        3. Logical consistency with context
        
        Respond with a JSON object:
        {{"faithfulness_score": 0.0-1.0, "explanation": "brief explanation"}}
        """
        
        try:
            response = self.llm.invoke([
                SystemMessage(content="You are an expert evaluator. Respond only with valid JSON."),
                HumanMessage(content=eval_prompt)
            ])
            
            import json as json_module
            result = json_module.loads(response.content)
            return result.get("faithfulness_score", 0.5)
        
        except Exception as e:
            logger.error(f"Error evaluating faithfulness: {e}")
            return 0.5
    
    def evaluate_relevance(self, question: str, answer: str) -> float:
        """
        Evaluate answer relevance: Does the answer address the question?
        
        Args:
            question: The evaluation question
            answer: Generated answer
            
        Returns:
            Relevance score (0.0-1.0)
        """
        eval_prompt = f"""
        Question: {question}
        
        Answer:
        {answer}
        
        Evaluate whether the answer directly addresses the question.
        Consider:
        1. Does it answer the specific question asked?
        2. Is the answer complete or does it miss key points?
        3. Is the information presented clearly?
        
        Respond with a JSON object:
        {{"relevance_score": 0.0-1.0, "explanation": "brief explanation"}}
        """
        
        try:
            response = self.llm.invoke([
                SystemMessage(content="You are an expert evaluator. Respond only with valid JSON."),
                HumanMessage(content=eval_prompt)
            ])
            
            import json as json_module
            result = json_module.loads(response.content)
            return result.get("relevance_score", 0.5)
        
        except Exception as e:
            logger.error(f"Error evaluating relevance: {e}")
            return 0.5
    
    def evaluate_single_question(self, question: str) -> Dict[str, Any]:
        """
        Evaluate the system on a single question.
        
        Args:
            question: The test question
            
        Returns:
            Evaluation result dictionary
        """
        logger.info(f"Evaluating: {question}")
        
        # Run agent on question
        result = self.agent.run(question)
        
        # Extract components
        retrieved_chunks = result.get("retrieved_chunks", [])
        answer = result.get("final_answer", "")
        context = "\n".join([chunk.content for chunk in retrieved_chunks])
        
        # Evaluate different aspects
        context_precision = self.evaluate_context_precision(question, retrieved_chunks)
        faithfulness = self.evaluate_faithfulness(question, context, answer)
        relevance = self.evaluate_relevance(question, answer)
        
        # Calculate overall score
        overall = (context_precision + faithfulness + relevance) / 3.0
        
        # Add to metrics
        self.metrics.add_scores(context_precision, faithfulness, relevance, overall)
        
        return {
            "question": question,
            "answer": answer,
            "context_precision": context_precision,
            "faithfulness": faithfulness,
            "relevance": relevance,
            "overall_score": overall,
            "retrieved_chunks_count": len(retrieved_chunks),
        }
    
    def run_evaluation(self, num_questions: int = None) -> Dict[str, Any]:
        """
        Run full evaluation on test questions.
        
        Args:
            num_questions: Number of test questions to evaluate (None = all)
            
        Returns:
            Full evaluation report
        """
        logger.info("=" * 70)
        logger.info("STARTING EVALUATION")
        logger.info("=" * 70)
        
        questions = self.TEST_QUESTIONS[:num_questions] if num_questions else self.TEST_QUESTIONS
        
        results = []
        for i, question in enumerate(questions, 1):
            logger.info(f"\n[{i}/{len(questions)}] Evaluating question...")
            
            try:
                result = self.evaluate_single_question(question)
                results.append(result)
                
                logger.info(f"Scores - Context Precision: {result['context_precision']:.2%}, "
                           f"Faithfulness: {result['faithfulness']:.2%}, "
                           f"Relevance: {result['relevance']:.2%}")
            
            except Exception as e:
                logger.error(f"Error evaluating question: {e}")
                results.append({
                    "question": question,
                    "error": str(e)
                })
        
        # Generate summary
        summary = self.metrics.get_summary()
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "num_questions_evaluated": len(questions),
            "detailed_results": results,
            "summary_metrics": summary,
        }
        
        return report


def main():
    """Main evaluation script."""
    logging.basicConfig(level=logging.INFO)
    
    evaluator = Evaluator()
    
    # Run evaluation (reduce number for faster testing)
    report = evaluator.run_evaluation(num_questions=5)
    
    # Print summary
    print("\n" + "=" * 70)
    print("EVALUATION SUMMARY")
    print("=" * 70)
    
    summary = report["summary_metrics"]
    print(f"Questions Evaluated: {summary['num_questions']}")
    print(f"Average Context Precision: {summary['avg_context_precision']:.2%}")
    print(f"Average Faithfulness: {summary['avg_faithfulness']:.2%}")
    print(f"Average Relevance: {summary['avg_relevance']:.2%}")
    print(f"Average Overall Score: {summary['avg_overall']:.2%}")
    
    # Save report to file
    output_file = "evaluation_report.json"
    with open(output_file, "w") as f:
        json.dump(report, f, indent=2)
    
    print(f"\nFull report saved to: {output_file}")
    print("=" * 70)


if __name__ == "__main__":
    main()
