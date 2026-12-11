import { useState } from "react";
import { ArrowRight, Check, RotateCcw } from "lucide-react";
import { Link } from "react-router-dom";
import { wasteTypeQuestions } from "../data/wasteTypes";
import { saveQuiz } from "../data/learning";

export default function WasteTypeQuiz() {
  const [index, setIndex] = useState(0);
  const [answers, setAnswers] = useState([]);
  const complete = index === wasteTypeQuestions.length;
  const score = answers.filter((answer, i) => answer === wasteTypeQuestions[i].answer).length;
  const question = wasteTypeQuestions[index];
  return (
    <section className="card quiz-card">
      {complete ? (
        <>
          <span className="eyebrow">WASTE TYPES · PRACTICE COMPLETE</span>
          <h2>{score} of {wasteTypeQuestions.length} correct</h2>
          <p>Remember: breakdown, composting and recycling are different questions about the same item.</p>
          <button className="btn-primary wide waste-quiz-next" onClick={() => { setIndex(0); setAnswers([]); }}><RotateCcw size={17} /> Practise again</button>
          <Link className="text-button" to="/explore?view=waste-types">Review the waste-type guide <ArrowRight size={16} /></Link>
        </>
      ) : (
        <>
          <div className="quiz-topline"><span>WASTE TYPES · {index + 1} OF {wasteTypeQuestions.length}</span><span>{score} correct</span></div>
          <div className="progress-track"><div className="progress-fill" style={{ width: `${index / wasteTypeQuestions.length * 100}%` }} /></div>
          <h2>{question.question}</h2>
          <div className="quiz-options">
            {question.options.map((option) => (
              <button key={option} disabled={answers[index] !== undefined}
                className={`quiz-option ${answers[index] !== undefined && option === question.answer ? "correct" : answers[index] === option ? "incorrect" : ""}`}
                onClick={() => setAnswers((previous) => [...previous, option])}>
                {option}{answers[index] !== undefined && option === question.answer && <Check size={17} />}
              </button>
            ))}
          </div>
          {answers[index] !== undefined && <div className="quiz-feedback" role="status"><strong>{answers[index] === question.answer ? "That’s right!" : "Here’s the useful distinction."}</strong><p>{question.why}</p></div>}
          <button className="btn-primary wide waste-quiz-next" disabled={answers[index] === undefined}
            onClick={() => { if (index === wasteTypeQuestions.length - 1) saveQuiz(score, wasteTypeQuestions.length, "waste-types"); setIndex((value) => value + 1); }}>
            {index === wasteTypeQuestions.length - 1 ? "See your result" : "Next question"}<ArrowRight size={17} />
          </button>
        </>
      )}
    </section>
  );
}
