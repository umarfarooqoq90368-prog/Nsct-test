import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useState } from "react";
import { Card, Typography, Badge, Table } from "antd";
import { Loading, Alert } from "lucide-react";
import "./PreviousTests.css";
const PreviousTestsPage = ({ studentId }) => {
    const [exams, setExams] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    // Fetch examination history
    useEffect(() => {
        const fetchExamHistory = async () => {
            try {
                let url = "/api/examinations/status/";
                if (studentId) {
                    url += `?student_id=${studentId}`;
                }
                const res = await fetch(url);
                const data = await res.json();
                // Handle different response formats
                let examList = [];
                if (data && Array.isArray(data)) {
                    examList = data;
                }
                else if (data && data.examinations) {
                    examList = data.examinations;
                }
                else if (data && data.length) {
                    examList = data;
                }
                setExams(examList.map((exam) => ({
                    examination_id: exam.examination_id || exam.id,
                    part: exam.part || "part_a",
                    exam_type: exam.exam_type || "mock",
                    status: exam.status || "completed",
                    score: exam.score || 0,
                    percentage: exam.percentage || 0,
                    correct_count: exam.correct_count || 0,
                    total_questions: exam.total_questions || 0,
                    started_at: exam.started_at || "",
                    completed_at: exam.completed_at || null,
                })));
            }
            catch (error) {
                console.error("Failed to fetch exam history:", error);
                setError(error.message || "Failed to load examination history");
            }
            finally {
                setLoading(false);
            }
        };
        fetchExamHistory();
    }, [studentId]);
    if (loading) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (error) {
        return _jsx("div", { className: "center", children: _jsx(Alert, { title: "Error", content: error }) });
    }
    if (exams.length === 0) {
        return (_jsxs("div", { className: "center", style: { padding: "40px" }, children: [_jsx(Loading, { size: "large" }), " ", "No examination history found. Start your first examination to see results here."] }));
    }
    return (_jsxs("div", { className: "previous-tests-page", children: [_jsx("header", { className: "tests-header", children: _jsxs(Card, { children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Examination History" }) }), _jsx(Card.Body, { children: _jsx(Typography.Paragraph, { children: "View all completed and in-progress examinations" }) })] }) }), _jsx("main", { className: "tests-main", children: _jsx(Table, { dataSource: exams, columns: [
                        {
                            title: "Exam ID",
                            dataIndex: "examination_id",
                            width: "80px",
                            render: (text) => text || "-",
                        },
                        {
                            title: "Part",
                            dataIndex: "part",
                            render: (text) => text ? text.replace("_", " ").toUpperCase() : "-",
                        },
                        {
                            title: "Type",
                            dataIndex: "exam_type",
                            render: (text) => text || "-",
                        },
                        {
                            title: "Status",
                            dataIndex: "status",
                            render: (text) => {
                                if (text === "completed") {
                                    return _jsx(Badge, { type: "success", children: "Completed" });
                                }
                                else if (text === "in_progress" || text === "pending") {
                                    return _jsx(Badge, { type: "pending", children: "In Progress" });
                                }
                                else if (text === "expired") {
                                    return _jsx(Badge, { type: "error", children: "Expired" });
                                }
                                return text;
                            },
                        },
                        {
                            title: "Score",
                            dataIndex: "score",
                            render: (text) => {
                                return text !== null && text !== undefined ? text : "N/A";
                            },
                        },
                        {
                            title: "%",
                            dataIndex: "percentage",
                            render: (text) => {
                                if (text !== null && text !== undefined) {
                                    return `${text.toFixed(1)}%`;
                                }
                                return "N/A";
                            },
                        },
                        {
                            title: "Correct",
                            dataIndex: "correct_count",
                            render: (text) => text || "0",
                        },
                        {
                            title: "Total",
                            dataIndex: "total_questions",
                            render: (text) => text || "0",
                        },
                        {
                            title: "Taken At",
                            dataIndex: "started_at",
                            render: (text) => {
                                if (text) {
                                    return new Date(text).toLocaleDateString();
                                }
                                return "-";
                            },
                        },
                        {
                            title: "Completed",
                            dataIndex: "completed_at",
                            render: (text) => {
                                if (text) {
                                    return new Date(text).toLocaleDateString();
                                }
                                "-";
                            },
                        },
                    ], loading: false }) })] }));
};
export default PreviousTestsPage;
