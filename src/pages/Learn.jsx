import { useState } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import {
  Sparkles,
  Check,
  ArrowRight,
  RotateCcw,
  Info,
  TrendingDown,
  Repeat2,
  Recycle,
  CheckCircle2,
  CircleHelp,
} from "lucide-react";
import {
  questions,
  getCategory,
  principles,
  saveQuiz,
  saveLesson,
  getLearningProgress,
} from "../data/learning";
import { PageHeading } from "../components/LearningUI";
import WasteTypeQuiz from "../components/WasteTypeQuiz";

export default function Learn() {
  const [params, setParams] = useSearchParams();
  const navigate = useNavigate();
  const [index, setIndex] = useState(-1);
  const [answers, setAnswers] = useState([]);
  const [reviewed, setReviewed] = useState(getLearningProgress().lessons);
  const lesson = params.get("lesson");
  const isPrinciple = !!principles[lesson];
  const isWasteType = lesson === "waste-types";
  const score = answers.filter(
    (answer, question) => answer === questions[question]?.answer
  ).length;
  const reset = () => {
    setIndex(0);
    setAnswers([]);
  };
  return (
    <div className="page-content">
      <PageHeading
        eyebrow="MAKE IT SECOND NATURE"
        title="Small lessons. Lasting habits."
      >
        Learn through everyday examples, one thoughtful choice at a time.
      </PageHeading>
      <div className="tabs" role="tablist" aria-label="Practice type">
        <button
          role="tab"
          aria-selected={!isPrinciple && !isWasteType}
          className={!isPrinciple && !isWasteType ? "active" : ""}
          onClick={() => setParams({})}
        >
          Sorting quiz
        </button>
        <button
          role="tab"
          aria-selected={isPrinciple}
          className={isPrinciple ? "active" : ""}
          onClick={() => setParams({ lesson: "reduce" })}
        >
          The 3 Rs
        </button>
        <button
          role="tab"
          aria-selected={isWasteType}
          className={isWasteType ? "active" : ""}
          onClick={() => setParams({ lesson: "waste-types" })}
        >
          Waste types
        </button>
      </div>
      {isWasteType ? (
        <WasteTypeQuiz />
      ) : isPrinciple ? (
        <>
          <div className="filter-chips">
            {Object.keys(principles).map((key) => (
              <button
                key={key}
                className={lesson === key ? "active" : ""}
                onClick={() => setParams({ lesson: key })}
              >
                {principles[key].title}
              </button>
            ))}
          </div>
          <section className="card lesson-summary">
            <span
              className="material-icon large"
              style={{ background: principles[lesson].color }}
            >
              {lesson === "reduce" ? (
                <TrendingDown size={30} />
              ) : lesson === "reuse" ? (
                <Repeat2 size={30} />
              ) : (
                <Recycle size={30} />
              )}
            </span>
            <h2>{principles[lesson].subtitle}</h2>
            <p>{principles[lesson].text}</p>
          </section>
          <section className="lesson-step">
            <span className="step-icon" style={{ background: "#edf2e5" }}>
              <Sparkles size={18} />
            </span>
            <div>
              <h3>Try it at school</h3>
              <p>{principles[lesson].example}</p>
            </div>
          </section>
          <div className="notice">
            <Info size={17} />
            <span>
              Start with reducing what you need, reuse what is useful, and
              recycle accepted materials when they reach the end of their use.
            </span>
          </div>
          <button
            className="btn-primary wide"
            disabled={reviewed.includes(lesson)}
            onClick={() => {
              saveLesson(lesson);
              setReviewed(getLearningProgress().lessons);
            }}
          >
            <Check size={17} />
            {reviewed.includes(lesson) ? "Lesson reviewed" : "Mark as reviewed"}
          </button>
          <button
            className="text-button"
            style={{ marginTop: 14 }}
            onClick={() => navigate("/scan")}
          >
            Explore an item of your own
            <ArrowRight size={16} />
          </button>
        </>
      ) : index < 0 ? (
        <section className="card quiz-intro">
          <span
            className="material-icon large"
            style={{ color: "#8b7548", background: "#f6ecd9" }}
          >
            <Sparkles size={32} strokeWidth={1.6} />
          </span>
          <h2>Think you know where it goes?</h2>
          <p>
            Identify the category of five familiar items. Every answer comes
            with an explanation.
          </p>
          <div className="quiz-facts">
            <span>5 questions</span>
            <span>No timer</span>
            <span>Learn as you go</span>
          </div>
          <button className="btn-primary wide" onClick={reset}>
            Start the quiz
            <ArrowRight size={17} />
          </button>
        </section>
      ) : index >= questions.length ? (
        <section className="card quiz-intro">
          <div className="score-orb">
            <strong>
              {score}/{questions.length}
            </strong>
            <span>categories identified</span>
          </div>
          <h2>
            {score === questions.length
              ? "You know your materials!"
              : "Every answer is a chance to learn."}
          </h2>
          <p>
            {score === questions.length
              ? "Keep applying these clues to the objects around you."
              : "Review the explanations and give it another go when you’re ready."}
          </p>
          <div className="quiz-review">
            {questions.map((question, i) => (
              <div className="review-line" key={question.item}>
                {answers[i] === question.answer ? (
                  <CheckCircle2 size={18} color="#568563" />
                ) : (
                  <CircleHelp size={18} color="#b59459" />
                )}
                <span>
                  {question.item}
                  <br />
                  <strong>{getCategory(question.answer).name}</strong>
                </span>
              </div>
            ))}
          </div>
          <button className="btn-primary wide" onClick={reset}>
            <RotateCcw size={17} />
            Practice again
          </button>
          <button
            className="text-button"
            style={{ marginTop: 10 }}
            onClick={() => navigate("/notebook")}
          >
            View your learning progress
            <ArrowRight size={16} />
          </button>
        </section>
      ) : (
        <section className="card quiz-card">
          <div className="quiz-topline">
            <span>
              QUESTION {index + 1} OF {questions.length}
            </span>
            <span>{score} correct</span>
          </div>
          <div className="progress-track">
            <div
              className="progress-fill"
              style={{ width: `${(index / questions.length) * 100}%` }}
            />
          </div>
          <h2>{questions[index].item}</h2>
          <p className="clue">{questions[index].clue}</p>
          <div className="quiz-options">
            {questions[index].options.map((option) => (
              <button
                key={option}
                disabled={answers[index] !== undefined}
                className={`quiz-option ${
                  answers[index] !== undefined &&
                  option === questions[index].answer
                    ? "correct"
                    : answers[index] === option
                    ? "incorrect"
                    : ""
                }`}
                onClick={() =>
                  setAnswers((previous) => [
                    ...previous.slice(0, index),
                    option,
                  ])
                }
              >
                {getCategory(option).name}
                {answers[index] !== undefined &&
                  option === questions[index].answer && <Check size={17} />}
              </button>
            ))}
          </div>
          {answers[index] !== undefined && (
            <div className="quiz-feedback" role="status">
              <strong>
                {answers[index] === questions[index].answer
                  ? "That’s right!"
                  : `This item belongs to ${getCategory(
                      questions[index].answer
                    ).name.toLowerCase()}.`}
              </strong>
              <p>{questions[index].why}</p>
            </div>
          )}
          <button
            className="btn-primary wide"
            style={{ marginTop: 20 }}
            disabled={answers[index] === undefined}
            onClick={() => {
              if (index === questions.length - 1)
                saveQuiz(score, questions.length);
              setIndex((value) => value + 1);
            }}
          >
            {index === questions.length - 1
              ? "See what you learned"
              : "Next question"}
            <ArrowRight size={17} />
          </button>
        </section>
      )}
    </div>
  );
}
