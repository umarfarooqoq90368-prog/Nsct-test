import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useState } from "react";
import { Button, Card, Col, Row, Typography, Badge, Spinner, Form } from "antd";
import { Clock } from "lucide-react";
import "./Examination.css";
const ExaminationPage = () => {
    const [examState, setExamState] = useState(null);
    const [loading, setLoading] = useState(true);
    const [showResults, setShowResults] = useState(false);
    const [autoSaveTimer, setAutoSaveTimer] = useState(null);
    // Fetch examination state
    useEffect(() => {
        const loadExam = async () => {
            try {
                const res = await fetch("/api/examinations/start/?part=part_a&exam_type=mock");
                const data = await res.json();
                // Initialize exam state with answers object
                const initialAnswers = {};
                // We don't know question IDs yet, they'll be populated as we fetch questions
                setExamState({
                    exam_id: data.examination_id,
                    exam_token: data.exam_token,
                    part: data.part,
                    duration_minutes: data.duration_minutes,
                    start_time: data.start_time,
                    end_time: data.end_time,
                    time_remaining_seconds: data.time_remaining_seconds,
                    questions: [], // Will be populated
                    current_question_index: 0,
                    answers: initialAnswers,
                    is_submitted: false,
                    is_expired: false,
                    questions_answered: 0,
                    questions_flagged_for_review: 0,
                });
            }
            catch (error) {
                console.error("Failed to load examination:", error);
            }
            finally {
                setLoading(false);
            }
        };
        loadExam();
    }, []);
    // Periodic timer update - server-authoritative
    useEffect(() => {
        if (!examState || examState.is_submitted || examState.is_expired)
            return;
        const interval = setInterval(async () => {
            try {
                const res = await fetch(`/api/examinations/status/?examination_id=${examState.exam_id}`);
                const data = await res.json();
                if (data.is_expired) {
                    clearInterval(interval);
                    setExamState(prev => ({
                        ...prev,
                        is_expired: true,
                        time_remaining_seconds: 0,
                    }));
                    // Auto-submit
                    setShowResults(true);
                    return;
                }
                if (data.time_remaining_seconds !== undefined) {
                    setExamState(prev => ({
                        ...prev,
                        time_remaining_seconds: data.time_remaining_seconds,
                    }));
                }
            }
            catch (error) {
                console.error("Timer error:", error);
            }
        }, 1000);
        return () => clearInterval(interval);
    }, [examState]);
    // Auto-save answers every 10 seconds
    useEffect(() => {
        if (!examState || examState.is_submitted || examState.is_expired)
            return;
        const timer = setInterval(() => {
            if (examState.current_question_index >= 0 && examState.answers[examState.current_question_index]) {
                // Record answer server-authoritatively
                fetch("/api/examinations/record-answer/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": document.querySelector('[name=csrftoken]')?.value || "",
                    },
                    body: JSON.stringify({
                        examination_id: examState.exam_id,
                        question_id: examState.current_question_index + 1, // +1 because questions are 1-indexed
                        answer: examState.answers[examState.current_question_index],
                    }),
                }).catch(err => console.error("Auto-save error:", err));
            }
        }, 10000); // 10 seconds
        setAutoSaveTimer(timer);
        return () => clearInterval(timer);
    }, [examState]);
    // Navigate to next question
    const nextQuestion = () => {
        if (!examState || examState.is_submitted || examState.is_expired)
            return;
        const nextIndex = examState.current_question_index + 1;
        if (nextIndex < examState.questions.length) {
            // Auto-save current answer before navigating
            const currentAnswer = examState.answers[examState.current_question_index];
            if (currentAnswer) {
                fetch("/api/examinations/record-answer/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        examination_id: examState.exam_id,
                        question_id: examState.current_question_index + 1,
                        answer: currentAnswer,
                    }),
                }).catch(err => console.error("Navigate save error:", err));
            }
            setExamState(prev => ({
                ...prev,
                current_question_index: nextIndex,
            }));
        }
    };
    // Navigate to previous question
    const prevQuestion = () => {
        if (!examState || examState.is_submitted || examState.is_expired)
            return;
        const prevIndex = examState.current_question_index - 1;
        if (prevIndex >= 0) {
            setExamState(prev => ({
                ...prev,
                current_question_index: prevIndex,
            }));
        }
    };
    // Select an answer option
    const selectAnswer = (option) => {
        if (!examState || examState.is_submitted || examState.is_expired)
            return;
        // Auto-save the selected answer
        setExamState(prev => ({
            ...prev,
            answers: {
                ...prev.answers,
                [prev.current_question_index]: option,
            },
        }));
        // Record server-authoritatively
        fetch("/api/examinations/record-answer/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                examination_id: examState.exam_id,
                question_id: examState.current_question_index + 1,
                answer: option,
            }),
        }).catch(err => console.error("Answer save error:", err));
    };
    // Flag question for review
    const flagForReview = () => {
        if (!examState)
            return;
        setExamState(prev => {
            let newFlagged = prev.questions_flagged_for_review;
            if (prev.answers[prev.current_question_index]) {
                newFlagged += 1;
            }
            return {
                ...prev,
                questions_flagged_for_review: newFlagged,
            };
        });
    };
    // Submit examination
    const handleSubmit = async () => {
        if (!examState)
            return;
        // Record any remaining unanswered questions
        for (let i = 0; i < examState.questions.length; i++) {
            if (!examState.answers[i]) {
                // Mark as unanswered (empty string or "未作答")
                // We'll just record what's there
            }
        }
        // Final auto-save of all answers
        if (examState.answers && Object.keys(examState.answers).length > 0) {
            fetch("/api/examinations/submit/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": document.querySelector('[name=csrftoken]')?.value || "",
                },
                body: JSON.stringify({
                    examination_id: examState.exam_id,
                    answers: examState.answers,
                    time_spent_seconds: (examState.duration_minutes * 60 - examState.time_remaining_seconds),
                }),
            }).then(async (res) => {
                const data = await res.json();
                setExamState(prev => ({
                    ...prev,
                    is_submitted: true,
                }));
                setShowResults(true);
            }).catch(err => console.error("Submit error:", err));
        }
        else {
            setShowResults(true);
        }
    };
    if (loading) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (!examState) {
        return _jsx("div", { className: "center", children: "Examination configuration not found" });
    }
    if (examState.is_expired || showResults) {
        // Show results page
        return _jsx(ResultsPage, { exam_id: examState.exam_id, exam_token: examState.exam_token, onRetry: false });
    }
    // Main examination interface
    const { exam_id, exam_token, part, duration_minutes, time_remaining_seconds, questions, current_question_index, answers, is_submitted, is_expired, questions_answered, questions_flagged_for_review } = examState;
    const { duration_minutes: dur, section_i_marks, section_ii_marks } = examState || {};
    // Calculate percentage based on time
    const totalQuestions = questions.length;
    const currentQuestion = questions[current_question_index];
    const currentAnswer = answers[current_question_index] || "";
    return (_jsxs("div", { className: "examination-page", children: [_jsxs("header", { className: "exam-header", children: [_jsxs("div", { className: "exam-info", children: [_jsxs(Badge, { type: "info", children: [part.toUpperCase(), " Examination"] }), _jsxs("span", { children: ["#", exam_id] })] }), _jsxs("div", { className: "timer-display", children: [_jsx(Clock, { size: "14" }), " ", time_remaining_seconds, " seconds"] })] }), _jsxs("div", { className: "exam-container", children: [_jsx("div", { className: "question-palette", children: questions.map((q, idx) => (_jsx("div", { className: `palette-item ${answers[idx] ? 'answered' : 'unanswered'} ${idx === current_question_index ? 'current' : ''}`, onClick: () => {
                                setExamState(prev => ({
                                    ...prev,
                                    current_question_index: idx,
                                }));
                            }, children: idx + 1 }, q.id))) }), _jsx("div", { className: "question-area", children: currentQuestion ? (_jsxs(Card, { className: "question-card", children: [_jsx(Card.Header, { children: _jsxs(Typography.Title3, { children: ["Question ", current_question_index + 1, " of ", totalQuestions] }) }), _jsx(Card.Meta, { children: _jsx(Typography.Paragraph, { children: currentQuestion.question_text }) }), _jsxs(Card.Body, { children: [_jsx(Typography.Paragraph, { children: _jsx("strong", { children: "Select your answer:" }) }), _jsx(Form, { initialValues: { answer: currentAnswer }, onFinish: ({ answer }) => selectAnswer(answer), children: _jsx(Form.Item, { children: _jsxs(Button.Group, { size: "large", vertical: true, children: [_jsx(Form.Item, { label: "Option A", children: _jsx(Button, { type: "primary", selected: currentAnswer === 'A', onClick: () => selectAnswer('A'), children: currentQuestion.option_a }) }), _jsx(Form.Item, { label: "Option B", children: _jsx(Button, { type: "primary", selected: currentAnswer === 'B', onClick: () => selectAnswer('B'), children: currentQuestion.option_b }) }), _jsx(Form.Item, { label: "Option C", children: _jsx(Button, { type: "primary", selected: currentAnswer === 'C', onClick: () => selectAnswer('C'), children: currentQuestion.option_c }) }), _jsx(Form.Item, { label: "Option D", children: _jsx(Button, { type: "primary", selected: currentAnswer === 'D', onClick: () => selectAnswer('D'), children: currentQuestion.option_d }) })] }) }) }), currentAnswer && (_jsx(Typography.Paragraph, { children: _jsxs("small", { children: [currentAnswer === 'A' ? currentQuestion.option_a :
                                                        currentAnswer === 'B' ? currentQuestion.option_b :
                                                            currentAnswer === 'C' ? currentQuestion.option_c :
                                                                currentQuestion.option_d, "marked as your answer"] }) }))] }), _jsx(Card.Footer, { children: _jsxs(Row, { children: [_jsx(Col, { span: 12, children: _jsxs(Button, { type: "primary", onClick: prevQuestion, disabled: current_question_index === 0, style: { width: "100%" }, children: [_jsx(LeftRounded, {}), " Previous"] }) }), _jsx(Col, { span: 12, children: _jsxs(Button, { type: "primary", onClick: nextQuestion, disabled: current_question_index >= totalQuestions - 1, style: { width: "100%" }, children: ["Next ", _jsx(RightRounded, {})] }) })] }) })] })) : (_jsxs("div", { className: "center", children: [_jsx(Spinner, { size: "large" }), " Loading question..."] })) })] }), _jsx("footer", { className: "exam-footer", children: _jsx(Button, { disabled: is_submitted || is_expired, type: "primary", onClick: handleSubmit, style: { width: "100%", marginTop: 20 }, children: is_submitted ? "Submitted" : is_expired ? "Time Expired" : "Submit Examination" }) })] }));
};
export default ExaminationPage;
