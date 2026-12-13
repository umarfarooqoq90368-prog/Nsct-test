import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useState } from "react";
import { Button, Card, Typography, Badge, Spinner } from "antd";
import { Globe } from "lucide-react";
import "./ExamInstructions.css";
const ExamInstructionsPage = () => {
    const [examInfo, setExamInfo] = useState(null);
    const [loading, setLoading] = useState(true);
    // Fetch exam configuration
    useEffect(() => {
        const loadExamInfo = async () => {
            try {
                const res = await fetch("/api/examinations/start/?part=part_a&exam_type=mock");
                const data = await res.json();
                setExamInfo({
                    exam_type: data.exam_type,
                    part: data.part,
                    duration_minutes: data.duration_minutes,
                    total_questions: data.questions_available,
                    section_i_marks: data.section_i_marks,
                    section_ii_marks: data.section_ii_marks,
                });
            }
            catch (error) {
                console.error("Failed to load exam info:", error);
            }
            finally {
                setLoading(false);
            }
        };
        loadExamInfo();
    }, []);
    if (loading) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (!examInfo) {
        return _jsx("div", { className: "center", children: "Exam configuration not found" });
    }
    const { duration_minutes, total_questions, section_i_marks, section_ii_marks } = examInfo;
    return (_jsxs("div", { className: "exam-instructions-page", children: [_jsx("header", { className: "page-header", children: _jsxs("h1", { children: [_jsx(Globe, { size: "lg" }), " Online NSCT Examination"] }) }), _jsx("div", { className: "container", children: _jsxs(Card, { className: "exam-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Examination Instructions" }) }), _jsxs(Card.Body, { children: [_jsx(Typography.Paragraph, { children: _jsxs(Badge, { type: "info", children: [exam_info.part.toUpperCase(), " Examination"] }) }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Duration:" }), " ", duration_minutes, " minutes"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Total Questions:" }), " ", total_questions] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Section I (Computing Core):" }), " ", section_i_marks, " marks (75%)"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Section II (Domain Core):" }), " ", section_ii_marks, " marks (25%)"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Question Format:" }), " Multiple Choice Questions (MCQ)"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Answer Format:" }), " Four options (A, B, C, D) with one correct answer"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Marking:" }), " Equal marks per question, no negative marking"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Navigation:" }), " Previous, Next, and Question palette navigation"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Auto-save:" }), " Answers are saved automatically every 10 seconds"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Submission:" }), " Automatic submission on expiry or manual submission"] })] }), _jsx(Card.Footer, { children: _jsx(Button, { primary: true, onClick: () => window.location.href = "/dashboard/full-exam", style: { width: "100%" }, children: "Start Examination" }) })] }) })] }));
};
export default ExamInstructionsPage;
