import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useState } from "react";
import { Button, Card, Col, Row, Typography, Badge, Table } from "antd";
import "./Results.css";
const ResultsPage = ({ exam_id, exam_token, onRetry }) => {
    const [result, setResult] = useState(null);
    const [loadingQuestions, setLoadingQuestions] = useState(true);
    const [showQuestionDetail, setShowQuestionDetail] = useState(false);
    const [currentQuestionIdx, setCurrentQuestionIdx] = useState(0)[showResults, setShowResults] = useState(false);
    // Fetch examination result
    useEffect(() => {
        const fetchResult = async () => {
            try {
                const res = await fetch(`/api/examinations/status/?examination_id=${exam_id}`);
                const data = await res.json();
                // If we get result data (score, etc.)
                if (data.percentage !== undefined) {
                    setResult({
                        examination_id: data.examination_id,
                        score: data.score || 0,
                        percentage: data.percentage || 0,
                        correct_count: data.correct_count || 0,
                        total_questions: data.total_questions || 0,
                        part_a_score: data.part_a_score || 0,
                        part_b_score: data.part_b_score || 0,
                        part_a_max: data.part_a_max || 75,
                        part_b_max: data.part_b_max || 25,
                        status: data.status || "completed",
                        completed_at: data.completed_at || new Date().toISOString(),
                        question_results: data.question_results || [],
                    });
                }
            }
            catch (error) {
                console.error("Failed to fetch result:", error);
            }
            finally {
                setLoadingQuestions(false);
            }
        };
        fetchResult();
    }, [exam_id]);
    if (loadingQuestions) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (!result) {
        return _jsx("div", { className: "center", children: "Examination result not found" });
    }
    const { score, percentage, correct_count, total_questions, part_a_score, part_b_score, part_a_max, part_b_max, status, completed_at, question_results } = result;
    // Compute performance band
    let performanceBand = "Competent";
    if (percentage >= 80)
        performanceBand = "Distinguished";
    else if (percentage >= 65)
        performanceBand = "Proficient";
    else if (percentage >= 50)
        performanceBand = "Competent";
    else
        performanceBand = "Not yet competent";
    return (_jsxs("div", { className: "results-page", children: [_jsx("header", { className: "results-header", children: _jsxs(Card, { className: "result-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Examination Results" }) }), _jsxs(Card.Meta, { children: [_jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Status:" }), " ", status] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Completed:" }), " ", completed_at ? new Date(completed_at).toLocaleString() : "N/A"] })] }), _jsxs(Card.Body, { children: [_jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Score:" }), " ", score, " / ", total_questions, " questions"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Percentage:" }), " ", percentage.toFixed(2), "%"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Correct Answers:" }), " ", correct_count, " out of ", total_questions] }), _jsxs(Row, { children: [_jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Part A (MCQ):" }), " ", part_a_score, "/", part_a_max, " marks"] }) }), _jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Part B (Prompt):" }), " ", part_b_score, "/", part_b_max, " marks"] }) })] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Performance Band:" }), " ", _jsx(Badge, { type: percentage >= 80 ? "success" : percentage >= 65 ? "info" : percentage >= 50 ? "warning" : "error", children: performanceBand })] })] })] }) }), _jsx("main", { className: "results-main", children: _jsxs(Card, { children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Question-by-Question Review" }) }), _jsx(Card.Body, { children: question_results.length === 0 ? (_jsx(Typography.Paragraph, { children: "No detailed question data available. The examination has been scored but individual question results are not stored." })) : (_jsx(Table, { dataSource: question_results, columns: [
                                    {
                                        title: "Q#",
                                        dataIndex: "question_id",
                                        render: (text) => text || "-",
                                    },
                                    {
                                        title: "Question",
                                        dataIndex: "question_text",
                                        width: "40%",
                                        render: (text) => {
                                            if (!text)
                                                return "-";
                                            return text.length > 80 ? text.substring(0, 80) + "..." : text;
                                        },
                                    },
                                    {
                                        title: "Student Answer",
                                        dataIndex: "student_answer",
                                        render: (text) => {
                                            if (text === null)
                                                return "<span style='color: #8c8c8c'>Unanswered</span>";
                                            return text;
                                        },
                                    },
                                    {
                                        title: "Correct Answer",
                                        dataIndex: "correct_answer",
                                        render: (text) => text || "-",
                                    },
                                    {
                                        title: "Result",
                                        dataIndex: "is_correct",
                                        render: (text, record) => {
                                            if (record.is_correct === true) {
                                                return _jsx(Typography.Type, { children: "Correct" });
                                            }
                                            else if (record.is_correct === false) {
                                                return _jsx(Typography.Type, { children: "Incorrect" });
                                            }
                                            else {
                                                return _jsx(Typography.Type, { children: "Unanswered" });
                                            }
                                        },
                                    },
                                    {
                                        title: "Explanation",
                                        dataIndex: "explanation",
                                        width: "30%",
                                        render: (text) => {
                                            if (!text)
                                                return "No explanation available";
                                            return text.length > 100 ? text.substring(0, 100) + "..." : text;
                                        },
                                    },
                                ], loading: false })) })] }) }), _jsxs("footer", { className: "results-footer", children: [_jsx(Button, { onClick: onRetry, disabled: true, style: { marginRight: 10 }, children: "Retake" }), _jsx(Button, { onClick: () => window.history.back(), children: "Back to Dashboard" })] })] }));
};
export default ResultsPage;
