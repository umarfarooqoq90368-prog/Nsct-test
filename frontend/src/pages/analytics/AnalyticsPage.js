import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import React, { useEffect, useState } from "react";
import { Card, Col, Row, Typography, Spinner, Alert, Badge } from "antd";
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";
import "./Analytics.css";
const AnalyticsPage = () => {
    const [studentResult, setStudentResult] = useState(null);
    const [universityAnalytics, setUniversityAnalytics] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const queryClient = useQueryClient();
    // Load student result
    useEffect(() => {
        const loadStudentResult = async () => {
            try {
                const res = await fetch("/api/analytics/student/", {
                    credentials: "include",
                });
                const data = await res.json();
                if (data.success && data.results && data.results.length > 0) {
                    const result = data.results[0];
                    setStudentResult({
                        percentage: data.result.percentage,
                        grade: data.result.grade,
                        performance_category: data.result.performance_category,
                        part_a_score: data.result.part_a_score,
                        part_b_score: data.result.part_b_score,
                        total_score: data.result.total_score,
                        max_possible_score: data.result.max_possible_score,
                        completed_at: data.result.completed_at ? new Date(data.result.completed_at) : new Date(),
                        topic_performance: data.result.topic_performance || [],
                        subject_performance: data.result.subject_performance || [],
                        recommendations: data.result.recommendations || [],
                    });
                }
            }
            catch (error) {
                setError(error.message || "Failed to load student result");
            }
            finally {
                setLoading(false);
            }
        };
        loadStudentResult();
    }, []);
    // Load university analytics (admin only)
    useEffect(() => {
        const loadUniversityAnalytics = async () => {
            try {
                const res = await fetch("/api/analytics/university/", {
                    credentials: "include",
                });
                const data = await res.json();
                if (data.success) {
                    setUniversityAnalytics(data.aggregates);
                }
            }
            catch (error) {
                // Admin might not have access - that's OK
                console.log("University analytics not accessible (non-admin)");
            }
        };
        loadUniversityAnalytics();
    }, []);
    if (loading) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (error) {
        return _jsx(Alert, { title: "Error", content: error });
    }
    return (_jsx("div", { className: "analytics-page", children: _jsx("header", { className: "analytics-header", children: _jsxs(Card, { className: "analytics-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Performance Analytics" }) }), _jsx(Card.Body, { children: studentResult ? (_jsxs(React.Fragment, { children: [_jsxs(Card, { className: "result-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title4, { children: "Your Score Summary" }) }), _jsxs(Card.Body, { children: [_jsxs(Row, { children: [_jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Overall Percentage:" }), " ", studentResult.percentage.toFixed(2), "%"] }) }), _jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Overall Score:" }), " ", studentResult.total_score, "/", studentResult.max_possible_score] }) }), _jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Grade:" }), " ", _jsx(Badge, { type: studentResult.grade.toLowerCase(), children: studentResult.grade })] }) })] }), _jsxs(Row, { children: [_jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Part A:" }), " ", studentResult.part_a_score, " marks"] }) }), _jsx(Col, { span: 8, children: _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Part B:" }), " ", studentResult.part_b_score, " marks"] }) })] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Performance Category:" }), _jsx(Badge, { type: studentResult.performance_category.toLowerCase(), children: studentResult.performance_category })] })] })] }), studentResult.topic_performance.length > 0 && (_jsxs(Card, { className: "chart-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Topic-Wise Performance" }) }), _jsx(ResponsiveContainer, { width: "100%", height: 300, children: _jsxs(BarChart, { data: studentResult.topic_performance.map(t => ({ ...t, accuracy: t.accuracy })), children: [_jsx(XAxis, { dataKey: "topic" }), _jsx(YAxis, {}), _jsx(Tooltip, {}), _jsx(Legend, {}), _jsxs(Bar, { dataKey: "accuracy", fill: "#8884d8", children: [_jsx(LabelConnector, {}), _jsx(Label, { value: ({ value }) => `${value}%`, position: "end", angle: -Math.PI / 2, offset: -5, style: { fill: "#fff", fontSize: 12 } })] })] }) })] })), studentResult.subject_performance.length > 0 && (_jsxs(Card, { className: "chart-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Subject-Wise Performance" }) }), _jsx(ResponsiveContainer, { width: "100%", height: 300, children: _jsxs(BarChart, { data: studentResult.subject_performance.map(s => ({ ...s, accuracy: s.accuracy })), children: [_jsx(XAxis, { dataKey: "subject" }), _jsx(YAxis, {}), _jsx(Tooltip, {}), _jsx(Legend, {}), _jsxs(Bar, { dataKey: "accuracy", fill: "#82ca9d", children: [_jsx(LabelConnector, {}), _jsx(Label, { value: ({ value }) => `${value}%`, position: "end", angle: -Math.PI / 2, offset: -5, style: { fill: "#fff", fontSize: 12 } })] })] }) })] })), studentResult.recommendations.length > 0 && (_jsxs(Card, { className: "recommendations-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Personalized Recommendations" }) }), _jsx("ul", { children: studentResult.recommendations.map((rec, idx) => (_jsxs("li", { style: { marginBottom: 10, paddingLeft: 10, borderLeft: "2px solid #82ca9d" }, children: [_jsxs(Typography.Paragraph, { children: [rec.title, ":"] }), _jsx(Typography.Paragraph, { children: rec.description })] }, idx))) })] }))] })) : (_jsxs("div", { className: "center", children: [_jsx(Spinner, { size: "large" }), " Loading your results..."] })) })] }) }) }));
};
export default AnalyticsPage;
