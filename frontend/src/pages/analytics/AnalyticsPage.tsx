import React, { useEffect, useState } from "react"
import { 
  Card, Col, Row, Typography, 
  Button, Spinner, Alert
} from "antd"
import { UseQuery, UseMutation } from "@tanstack/react-query"
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts"
import { Globe, BarChart as BarIcon, Smile, Frown, 
  Loading, Clock, Shield } from "lucide-react"
import "./Analytics.css"

interface TopicPerformance {
  topic: string
  subject: string
  accuracy: number
  correct_count: number
  attempted_count: number
  cognitive_level?: string
  difficulty?: string
}

interface SubjectPerformance {
  subject: string
  program: string
  accuracy: number
  total_questions: number
  correct_count: number
  section_weight: number
  cognitive_level_distribution: Record<string, number>
}

interface StudentResult {
  percentage: number
  grade: string
  performance_category: string
  part_a_score: number
  part_b_score: number
  total_score: number
  max_possible_score: number
  completed_at: string
  topic_performance: TopicPerformance[]
  subject_performance: SubjectPerformance[]
  recommendations: any[]
}

interface UniversityAnalytics {
  total_students: number
  total_examinations: number
  average_percentage: number
  grade_distribution: Record<string, number>
  subject_performances: SubjectPerformance[]
  cognitive_distribution: Record<string, number>
  top_performers: Array<{name: string; percentage: number}>
  weak_topics: Array<{topic: string; frequency: number}>
}

const AnalyticsPage: React.FC = () => {
  const [studentResult, setStudentResult] = useState<StudentResult | null>(null)
  const [universityAnalytics, setUniversityAnalytics] = useState<UniversityAnalytics | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const queryClient = useQueryClient()

  // Load student result
  useEffect(() => {
    const loadStudentResult = async () => {
      try {
        const res = await fetch("/api/analytics/student/", {
          credentials: "include",
        })
        const data = await res.json()
        
        if (data.success && data.results && data.results.length > 0) {
          const result = data.results[0]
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
          })
        }
      } catch (error: any) {
        setError(error.message || "Failed to load student result")
      } finally {
        setLoading(false)
      }
    }

    loadStudentResult()
  }, [])

  // Load university analytics (admin only)
  useEffect(() => {
    const loadUniversityAnalytics = async () => {
      try {
        const res = await fetch("/api/analytics/university/", {
          credentials: "include",
        })
        const data = await res.json()
        
        if (data.success) {
          setUniversityAnalytics(data.aggregates)
        }
      } catch (error: any) {
        // Admin might not have access - that's OK
        console.log("University analytics not accessible (non-admin)")
      }
    }

    loadUniversityAnalytics()
  }, [])

  if (loading) {
    return <div className="center"><Spinner size="large" /></div>
  }

  if (error) {
    return <Alert title="Error" content={error} />
  }

  return (
    <div className="analytics-page">
      <header className="analytics-header">
        <Card className="analytics-card">
          <Card.Header>
            <Typography.Title3>Performance Analytics</Typography.Title3>
          </Card.Header>
          <Card.Body>
            {studentResult ? (
              <React.Fragment>
                {/* Student Score Summary */}
                <Card className="result-card">
                  <Card.Header>
                    <Typography.Title4>Your Score Summary</Typography.Title4>
                  </Card.Header>
                  <Card.Body>
                    <Row>
                      <Col span={8}>
                        <Typography.Paragraph>
                          <strong>Overall Percentage:</strong> {studentResult.percentage.toFixed(2)}%
                        </Typography.Paragraph>
                      </Col>
                      <Col span={8}>
                        <Typography.Paragraph>
                          <strong>Overall Score:</strong> {studentResult.total_score}/{studentResult.max_possible_score}
                        </Typography.Paragraph>
                      </Col>
                      <Col span={8}>
                        <Typography.Paragraph>
                          <strong>Grade:</strong> <Badge type={studentResult.grade.toLowerCase() as any}>
                            {studentResult.grade}
                          </Badge>
                        </Typography.Paragraph>
                      </Col>
                    </Row>
                    <Row>
                      <Col span={8}>
                        <Typography.Paragraph>
                          <strong>Part A:</strong> {studentResult.part_a_score} marks
                        </Typography.Paragraph>
                      </Col>
                      <Col span={8}>
                        <Typography.Paragraph>
                          <strong>Part B:</strong> {studentResult.part_b_score} marks
                        </Typography.Paragraph>
                      </Col>
                    </Row>
                    <Typography.Paragraph>
                      <strong>Performance Category:</strong> 
                        <Badge type={studentResult.performance_category.toLowerCase() as any}>
                          {studentResult.performance_category}
                        </Badge>
                      </Typography.Paragraph>
                    </Row>
                  </Card.Body>
                </Card>
                
                {/* Topic Performance Chart */}
                {studentResult.topic_performance.length > 0 && (
                  <Card className="chart-card">
                    <Card.Header>
                      <Typography.Title3>Topic-Wise Performance</Typography.Title3>
                    </Card.Body>
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={studentResult.topic_performance.map(t => ({...t, accuracy: t.accuracy}))}>
                        <XAxis dataKey="topic" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Bar dataKey="accuracy" fill="#8884d8">
                          <LabelConnector />
                          <Label
                            value={({ value }: any) => `${value}%`}
                            position="end"
                            angle={- Math.PI / 2}
                            offset {-5}
                            style={{ fill: "#fff", fontSize: 12 }}
                          />
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </Card>
                )}
                
                {/* Subject Performance Chart */}
                {studentResult.subject_performance.length > 0 && (
                  <Card className="chart-card">
                    <Card.Header>
                      <Typography.Title3>Subject-Wise Performance</Typography.Title3>
                    </Card.Body>
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={studentResult.subject_performance.map(s => ({...s, accuracy: s.accuracy}))}>
                        <XAxis dataKey="subject" />
                        <YAxis />
                        <Tooltip />
                        <Legend />
                        <Bar dataKey="accuracy" fill="#82ca9d">
                          <LabelConnector />
                          <Label
                            value={({ value }: any) => `${value}%`}
                            position="end"
                            angle={- Math.PI / 2}
                            offset {-5}
                            style={{ fill: "#fff", fontSize: 12 }}
                          />
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </Card>
                )}
                
                {/* Recommendations */}
                {studentResult.recommendations.length > 0 && (
                  <Card className="recommendations-card">
                    <Card.Header>
                      <Typography.Title3>Personalized Recommendations</Typography.Title3>
                    </Card.Body>
                    <ul>
                      {studentResult.recommendations.map((rec, idx) => (
                        <li key={idx} style={{ marginBottom: 10, paddingLeft: 10, borderLeft: "2px solid #82ca9d" }}>
                          <Typography.Paragraph>{rec.title}:</Typography.Paragraph>
                          <Typography.Paragraph>{rec.description}</Typography.Paragraph>
                        </li>
                      ))}
                    </ul>
                  </Card>
                )}
              </React.Fragment>
            ) : (
              <div className="center">
                <Spinner size="large" /> Loading your results...
              </div>
            )}
          </Card.Body>
        </Card>
      </header>

      {/* University Analytics (conditionally shown for admins) */}
      {universityAnalytics && (
        <Card className="univ-card">
          <Card.Header>
            <Typography.Title3>University-Level Aggregate Analytics</Typography.Title3>
          </Card.Body>
          <Card.Body>
            <Row>
              <Col span={4}>
                <Typography.Paragraph>
                  <strong>Total Students:</strong> {universityAnalytics.total_students}
                </Typography.Paragraph>
              </Col>
              <Col span={4}>
                <Typography.Paragraph>
                  <strong>Total Examinations:</strong> {universityAnalytics.total_examinations}
                </Typography.Paragraph>
              </Col>
              <Col span={4}>
                <Typography.Paragraph>
                  <strong>Average Percentage:</strong> {universityAnalytics.average_percentage.toFixed(2)}%
                </Typography.Paragraph>
              </Col>
            </Row>
            <Row>
              <Col span={6}>
                <Typography.Paragraph>
                  <strong>Grade Distribution:</strong> 
                  {Object.entries(universityAnalytics.grade_distribution)
                    .map(([k, v]) => `${k}: ${v}`)
                    .join(", ")}
                </Typography.Paragraph>
              </Col>
              <Col span={6}>
                <Typography.Paragraph>
                  <strong>Top Performers:</strong> {universityAnalytics.top_performers?.map((p: any) => `${p.name}: ${p.percentage}%`).join(", ") || "N/A"}
                </Typography.Paragraph>
              </Col>
              <Col span={6}>
                <Typography.Paragraph>
                  <strong>Weak Topics:</strong> {universityAnalytics.weak_topics?.map((w: any) => `${w.topic}: ${w.frequency}`).join(", ") || "N/A"}
                </Typography.Paragraph>
              </Col>
            </Row>
          </Card.Body>
        </Card>
      )}
    </div>
  )
}

export default AnalyticsPage