import React, { useEffect, useState } from "react"
import { 
  Button, Card, Col, Row, Typography, 
  Input, Form, Alert, InputNumber, Select
} from "antd"
import { UseQuery, UseMutation } from "@tanstack/react-query"
import { 
  FileText, Clock, Layout, 
  Edit, CheckCircle, 
  ClockCircle, ExclamationCircle 
} from "lucide-react"
import "./PartBExam.css"

interface PromptScenario {
  id: string
  title: string
  description: string
  scenario_name: string
  prompt_instructions: string
  estimated_time_minutes: number
}

interface PartBExamState {
  exam_id: number
  exam_token: string
  scenario: PromptScenario | null
  prompt_text: string
  word_count: number
  time_remaining_seconds: number
  is_submitted: boolean
  is_expired: boolean
  auto_save_interval: NodeJS.Timeout | null
}

const PartBExamPage: React.FC = () => {
  const [examState, setExamState] = useState<PartBExamState | null>(null)
  const [loading, setLoading] = useState(true)
  const [showResults, setShowResults] = useState(false)
  const [scenarios] = useState<PromptScenario[]>([
    { id: "smart_healthcare", title: "Smart Healthcare Management", description: "Manage smart healthcare systems", scenario_name: "smart_healthcare", prompt_instructions: "", estimated_time_minutes: 30 },
    { id: "flood_prediction", title: "Flood Prediction and Alert System", description: "Predict and alert for flooding", scenario_name: "flood_prediction", prompt_instructions: "", estimated_time_minutes: 30 },
    { id: "intelligent_transportation", title: "Intelligent Transportation System", description: "Build an intelligent transportation system", scenario_name: "intelligent_transportation", prompt_instructions: "", estimated_time_minutes: 30 },
    { id: "fraud_detection", title: "AI-Based Fraud Detection", description: "Detect AI-based fraud", scenario_name: "fraud_detection", prompt_instructions: "", estimated_time_minutes: 30 },
    { id: "university_management", title: "University Management Platform", description: "Manage university platform", scenario_name: "university_management", prompt_instructions: "", estimated_time_minutes: 30 },
    { id: "smart_agriculture", title: "Smart Agriculture System", description: "Build a smart agriculture system", scenario_name: "smart_agriculture", prompt_instructions: "", estimated_time_minutes: 30 },
    { id: "enterprise_info", title: "Enterprise Information System", description: "Build an enterprise information system", scenario_name: "enterprise_info", prompt_instructions: "", estimated_time_minutes: 30 },
  ])

  // Fetch examination state
  useEffect(() => {
    const loadExam = async () => {
      try {
        const res = await fetch("/api/examinations/start/?part=part_b&exam_type=mock")
        const data = await res.json()
        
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
        })
      } catch (error) {
        console.error("Failed to load Part B examination:", error)
      } finally {
        setLoading(false)
      }
    }

    loadExam()
  }, [])

  // Set scenario after exam starts
  useEffect(() => {
    if (!examState) return
    
    // Select first active scenario
    const scenario = scenarios.find(s => s.is_active) || scenarios[0]
    setExamState(prev => ({
      ...prev,
      scenario: scenario,
      prompt_text: "",
      word_count: 0,
    }))
  }, [examState])

  // Periodic timer update - server-authoritative
  useEffect(() => {
    if (!examState || examState.is_submitted || examState.is_expired) return

    const interval = setInterval(async () => {
      try {
        const res = await fetch(`/api/examinations/status/?examination_id=${examState.exam_id}`)
        const data = await res.json()
        
        if (data.is_expired) {
          clearInterval(interval)
          setExamState(prev => ({
            ...prev,
            is_expired: true,
            time_remaining_seconds: 0,
          }))
          setShowResults(true)
          return
        }
        
        if (data.time_remaining_seconds !== undefined) {
          setExamState(prev => ({
            ...prev,
            time_remaining_seconds: data.time_remaining_seconds,
          }))
        }
      } catch (error) {
        console.error("Part B timer error:", error)
      }
    }, 1000)

    return () => clearInterval(interval)
  }, [examState])

  // Auto-save prompt text every 5 seconds
  useEffect(() => {
    if (!examState || examState.is_submitted || examState.is_expired || !examState.scenario) return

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
      }).catch(err => console.error("Part B auto-save error:", err))
    }, 5000) // 5 seconds for prompt saving

    setExamState(prev => ({
      ...prev,
      auto_save_interval: timer,
    }))
    return () => clearInterval(timer)
  }, [examState])

  // Update word count
  const updateWordCount = (text: string) => {
    const words = text.trim().split(/\s+/).filter(w => w.length > 0).length
    setExamState(prev => ({
      ...prev,
      word_count: words,
    }))
  }

  // Handle prompt text change
  const handlePromptChange = (text: string) => {
    setExamState(prev => ({
      ...prev,
      prompt_text: text,
    }))
    updateWordCount(text)
  }

  // Manual submission
  const handleManualSubmit = async () => {
    if (!examState || examState.word_count < 300 || examState.word_count > 600) {
      Alert.warning({
        title: "Word Count Validation",
        content: "Prompt must be between 300 and 600 words. Current: " + examState.word_count + " words.",
        okText: "OK"
      })
      return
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
      const data = await res.json()
      setExamState(prev => ({
        ...prev,
        is_submitted: true,
      }))
      setShowResults(true)
    }).catch(err => console.error("Part B submit error:", err))
  }

  if (loading) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (!examState) {
    return <div className="center">Part B examination configuration not found</div>
  }

  if (examState.is_expired || showResults) {
    // Show results page
    return <ResultsPage 
      exam_id={examState.exam_id}
      exam_token={examState.exam_token}
      onRetry={false}
    />
  }

  const { 
    exam_id, exam_token, scenario, prompt_text, 
    word_count, time_remaining_seconds, is_submitted, is_expired
  } = examState

  // NSCT Part B specification: 300-600 words
  const wordCountStatus = 
    word_count >= 300 && word_count <= 600 ? 'valid' : 
    word_count < 300 ? 'too_short' : 'too_long'

  return (
    <div className="part-b-exam-page">
      <header className="part-b-header">
        <div className="part-b-info">
          <Badge type="warning">
            {scenario ? scenario.title : "Part B Examination"}
          </Badge>
        </div>
        <div className="part-b-timer">
          <ClockCircle size="14" /> {time_remaining_seconds} seconds
        </div>
      </header>

      <div className="part-b-container">
        {/* Scenario Info */}
        {scenario && (
          <Card className="scenario-card">
            <Card.Header>
              <Typography.Title4>{scenario.title}</Typography.Title4>
            </Card.Header>
            <Card.Meta>
              <Typography.Paragraph>{scenario.description}</Typography.Paragraph>
              <Typography.Paragraph>
                <small>Estimated time: {scenario.estimated_time_minutes} minutes</small>
              </Typography.Paragraph>
            </Card.Meta>
            <Card.Body>
              <Typography.Paragraph>
                <strong>Scenario:</strong> {scenario.scenario_name.replace(/_/g, ' ')}
              </Typography.Paragraph>
              <Typography.Paragraph>
                <strong>Instructions:</strong> {scenario.prompt_instructions || 'Write a prompt based on the scenario above.'}
              </Typography.Paragraph>
              <Typography.Paragraph>
                <strong>Word Count:</strong> {word_count} / 300-600 words
              </Typography.Paragraph>
            </Card.Body>
          </Card>
        )}

        {/* Prompt Editor */}
        <Card className="prompt-editor-card">
          <Card.Header>
            <Typography.Title3>Write Your Prompt</Typography.Title3>
          </Card.Header>
          <Card.Meta>
            <Typography.Paragraph>
              {word_count} words (minimum 300, maximum 600)
            </Typography.Paragraph>
          </Card.Meta>
          <Card.Body>
            <Input.TextArea
              rows={8}
              placeholder="Enter your prompt here... Describe the AI system, its architecture, objectives, and how it addresses the scenario. Consider edge cases and potential impacts."
              value={prompt_text}
              onChange={(e) => {
                const text = e.target.value
                handlePromptChange(text)
              }}
              style={{
                minHeight: '300px',
                fontSize: 14,
                padding: '12px',
              }}
            />
          </Card.Body>
          
          <Card.Footer>
            <Row>
              <Col span={12}>
                <Button
                  type="primary"
                  onClick={handleManualSubmit}
                  disabled={word_count < 300 || word_count > 600 || is_submitted}
                  style={{ width: "100%" }}
                >
                  {is_submitted ? "Submitted" : word_count < 300 ? 
                    "Add " + (300 - word_count) + " more words" : 
                    word_count > 600 ? 
                    "Reduce by " + (word_count - 600) + " words" : 
                    "Submit Prompt"
                  }
                </Button>
              </Col>
              <Col span={12}>
                <Button
                  type="default"
                  onClick={() => window.history.back()}
                  disabled={is_submitted}
                >
                  Cancel
                </Button>
              </Col>
            </Row>
          </Card.Footer>
        </Card>
      </div>
    </div>
  )
}

export default PartBExamPage