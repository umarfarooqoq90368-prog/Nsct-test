import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useState } from "react";
import { Button, Card, Col, Row, Typography, Input, Alert } from "antd";
import { ClockCircle } from "lucide-react";
import "./PartBExam.css";
const PartBExamPage = () => {
    const [examState, setExamState] = useState(null);
    const [loading, setLoading] = useState(true);
    const [showResults, setShowResults] = useState(false);
    const [scenarios] = useState([
        { id: "smart_healthcare", title: "Smart Healthcare Management", description: "Manage smart healthcare systems", scenario_name: "smart_healthcare", prompt_instructions: "", estimated_time_minutes: 30 },
        { id: "flood_prediction", title: "Flood Prediction and Alert System", description: "Predict and alert for flooding", scenario_name: "flood_prediction", prompt_instructions: "", estimated_time_minutes: 30 },
        { id: "intelligent_transportation", title: "Intelligent Transportation System", description: "Build an intelligent transportation system", scenario_name: "intelligent_transportation", prompt_instructions: "", estimated_time_minutes: 30 },
        { id: "fraud_detection", title: "AI-Based Fraud Detection", description: "Detect AI-based fraud", scenario_name: "fraud_detection", prompt_instructions: "", estimated_time_minutes: 30 },
        { id: "university_management", title: "University Management Platform", description: "Manage university platform", scenario_name: "university_management", prompt_instructions: "", estimated_time_minutes: 30 },
        { id: "smart_agriculture", title: "Smart Agriculture System", description: "Build a smart agriculture system", scenario_name: "smart_agriculture", prompt_instructions: "", estimated_time_minutes: 30 },
        { id: "enterprise_info", title: "Enterprise Information System", description: "Build an enterprise information system", scenario_name: "enterprise_info", prompt_instructions: "", estimated_time_minutes: 30 },
    ]);
    // Fetch examination state
    useEffect(() => {
        const loadExam = async () => {
            try {
                const res = await fetch("/api/examinations/start/?part=part_b&exam_type=mock");
                const data = await res.json();
                setExamState({
                    exam_id: data.examination_id,
                    exam_token: data.exam_token,
                    scenario: null, // Will be set separately
                    prompt_text: "",
                    word_count: 0,
                    time_remaining_seconds: data.time_remaining_seconds,
                    is_submitted: false,
                    is_expired: false,
                    auto_save_interval: null,
                });
            }
            catch (error) {
                console.error("Failed to load Part B examination:", error);
            }
            finally {
                setLoading(false);
            }
        };
        loadExam();
    }, []);
    // Set scenario after exam starts
    useEffect(() => {
        if (!examState)
            return;
        // Select first active scenario
        const scenario = scenarios.find(s => s.is_active) || scenarios[0];
        setExamState(prev => ({
            ...prev,
            scenario: scenario,
            prompt_text: "",
            word_count: 0,
        }));
    }, [examState]);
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
                console.error("Part B timer error:", error);
            }
        }, 1000);
        return () => clearInterval(interval);
    }, [examState]);
    // Auto-save prompt text every 5 seconds
    useEffect(() => {
        if (!examState || examState.is_submitted || examState.is_expired || !examState.scenario)
            return;
        const timer = setInterval(() => {
            fetch("/api/examinations/record-answer/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    examination_id: examState.exam_id,
                    question_id: 0, // Placeholder for Part B
                    answer: examState.prompt_text,
                }),
            }).catch(err => console.error("Part B auto-save error:", err));
        }, 5000); // 5 seconds for prompt saving
        setExamState(prev => ({
            ...prev,
            auto_save_interval: timer,
        }));
        return () => clearInterval(timer);
    }, [examState]);
    // Update word count
    const updateWordCount = (text) => {
        const words = text.trim().split(/\s+/).filter(w => w.length > 0).length;
        setExamState(prev => ({
            ...prev,
            word_count: words,
        }));
    };
    // Handle prompt text change
    const handlePromptChange = (text) => {
        setExamState(prev => ({
            ...prev,
            prompt_text: text,
        }));
        updateWordCount(text);
    };
    // Manual submission
    const handleManualSubmit = async () => {
        if (!examState || examState.word_count < 300 || examState.word_count > 600) {
            Alert.warning({
                title: "Word Count Validation",
                content: "Prompt must be between 300 and 600 words. Current: " + examState.word_count + " words.",
                okText: "OK"
            });
            return;
        }
        // Record final prompt text
        fetch("/api/examinations/submit/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": document.querySelector('[name=csrftoken]')?.value || "",
            },
            body: JSON.stringify({
                examination_id: examState.exam_id,
                answers: { "0": examState.prompt_text }, // Part B answer mapping
                time_spent_seconds: (examState.scenario?.estimated_time_minutes || 30) * 60,
            }),
        }).then(async (res) => {
            const data = await res.json();
            setExamState(prev => ({
                ...prev,
                is_submitted: true,
            }));
            setShowResults(true);
        }).catch(err => console.error("Part B submit error:", err));
    };
    if (loading) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (!examState) {
        return _jsx("div", { className: "center", children: "Part B examination configuration not found" });
    }
    if (examState.is_expired || showResults) {
        // Show results page
        return _jsx(ResultsPage, { exam_id: examState.exam_id, exam_token: examState.exam_token, onRetry: false });
    }
    const { exam_id, exam_token, scenario, prompt_text, word_count, time_remaining_seconds, is_submitted, is_expired } = examState;
    // NSCT Part B specification: 300-600 words
    const wordCountStatus = word_count >= 300 && word_count <= 600 ? 'valid' :
        word_count < 300 ? 'too_short' : 'too_long';
    return (_jsxs("div", { className: "part-b-exam-page", children: [_jsxs("header", { className: "part-b-header", children: [_jsx("div", { className: "part-b-info", children: _jsx(Badge, { type: "warning", children: scenario ? scenario.title : "Part B Examination" }) }), _jsxs("div", { className: "part-b-timer", children: [_jsx(ClockCircle, { size: "14" }), " ", time_remaining_seconds, " seconds"] })] }), _jsxs("div", { className: "part-b-container", children: [scenario && (_jsxs(Card, { className: "scenario-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title4, { children: scenario.title }) }), _jsxs(Card.Meta, { children: [_jsx(Typography.Paragraph, { children: scenario.description }), _jsx(Typography.Paragraph, { children: _jsxs("small", { children: ["Estimated time: ", scenario.estimated_time_minutes, " minutes"] }) })] }), _jsxs(Card.Body, { children: [_jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Scenario:" }), " ", scenario.scenario_name.replace(/_/g, ' ')] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Instructions:" }), " ", scenario.prompt_instructions || 'Write a prompt based on the scenario above.'] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Word Count:" }), " ", word_count, " / 300-600 words"] })] })] })), _jsxs(Card, { className: "prompt-editor-card", children: [_jsx(Card.Header, { children: _jsx(Typography.Title3, { children: "Write Your Prompt" }) }), _jsx(Card.Meta, { children: _jsxs(Typography.Paragraph, { children: [word_count, " words (minimum 300, maximum 600)"] }) }), _jsx(Card.Body, { children: _jsx(Input.TextArea, { rows: 8, placeholder: "Enter your prompt here... Describe the AI system, its architecture, objectives, and how it addresses the scenario. Consider edge cases and potential impacts.", value: prompt_text, onChange: (e) => {
                                        const text = e.target.value;
                                        handlePromptChange(text);
                                    }, style: {
                                        minHeight: '300px',
                                        fontSize: 14,
                                        padding: '12px',
                                    } }) }), _jsx(Card.Footer, { children: _jsxs(Row, { children: [_jsx(Col, { span: 12, children: _jsx(Button, { type: "primary", onClick: handleManualSubmit, disabled: word_count < 300 || word_count > 600 || is_submitted, style: { width: "100%" }, children: is_submitted ? "Submitted" : word_count < 300 ?
                                                    "Add " + (300 - word_count) + " more words" :
                                                    word_count > 600 ?
                                                        "Reduce by " + (word_count - 600) + " words" :
                                                        "Submit Prompt" }) }), _jsx(Col, { span: 12, children: _jsx(Button, { type: "default", onClick: () => window.history.back(), disabled: is_submitted, children: "Cancel" }) })] }) })] })] })] }));
};
export default PartBExamPage;
