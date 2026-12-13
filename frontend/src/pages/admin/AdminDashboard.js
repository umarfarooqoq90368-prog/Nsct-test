import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
import { useEffect, useState } from "react";
import { Typography, Dropdown, Spinner, Badge } from "antd";
import { Shield } from "lucide-react";
import { API_BASE_URL } from "../utils/api";
import "./AdminDashboard.css";
const AdminDashboard = () => {
    const [currentUser, setCurrentUser] = useState(null);
    const [selectedTab, setSelectedTab] = useState('dashboard');
    const [confirmModal, setConfirmModal] = useState({ show: false, id: null, action: '' });
    const queryClient = useQueryClient();
    // Check authentication and role
    useEffect(() => {
        const checkAuth = async () => {
            try {
                const res = await fetch(`${API_BASE_URL}/api/auth/me`, {
                    credentials: "include",
                });
                const data = await res.json();
                if (data.success) {
                    setCurrentUser(data.user);
                }
                else {
                    window.location.href = "/login";
                }
            }
            catch (error) {
                window.location.href = "/login";
            }
        };
        checkAuth();
    }, []);
    // Tab navigation
    const tabs = [
        { label: 'Dashboard', key: 'dashboard' },
        { label: 'Universities', key: 'universities' },
        { label: 'Departments', key: 'departments' },
        { label: 'Programs', key: 'programs' },
        { label: 'Subjects', key: 'subjects' },
        { label: 'Syllabus', key: 'syllabus' },
        { label: 'Questions', key: 'questions' },
        { label: 'Examinations', key: 'exams' },
        { label: 'Evaluations', key: 'evaluations' },
        { label: 'Analytics', key: 'analytics' },
    ];
    // Load data based on tab
    const [tabData, setTabData] = useState(null);
    const [loading, setLoading] = useState(true);
    useEffect(() => {
        const loadTabData = async () => {
            if (!currentUser)
                return;
            setLoading(true);
            try {
                const userRole = currentUser.role;
                // Fetch data based on role and selected tab
                let data = null;
                if (userRole === 'super_admin') {
                    // Super admin sees all data
                    switch (selectedTab) {
                        case 'universities':
                            const uniRes = await fetch(`${API_BASE_URL}/api/universities/`, {
                                credentials: "include",
                            });
                            data = await uniRes.json();
                            break;
                        case 'departments':
                            const deptRes = await fetch(`${API_BASE_URL}/api/departments/`, {
                                credentials: "include",
                            });
                            data = await deptRes.json();
                            break;
                        case 'programs':
                            const progRes = await fetch(`${API_BASE_URL}/api/programs/`, {
                                credentials: "include",
                            });
                            data = await progRes.json();
                            break;
                        case 'subjects':
                            const subjRes = await fetch(`${API_BASE_URL}/api/subjects/`, {
                                credentials: "include",
                            });
                            data = await subjRes.json();
                            break;
                        case 'evaluations':
                            const evalRes = await fetch(`${API_BASE_URL}/api/prompts/evaluations/`, {
                                credentials: "include",
                            });
                            data = await evalRes.json();
                            break;
                        case 'analytics':
                            const analyRes = await fetch(`${API_BASE_URL}/api/analytics/university/`, {
                                credentials: "include",
                            });
                            data = await analyRes.json();
                            break;
                    }
                }
                else if (userRole === 'university_admin') {
                    // University admin sees only their university data
                    const uniName = currentUser.university_name || currentUser.university;
                    switch (selectedTab) {
                        case 'dashboard':
                            const dashRes = await fetch(`${API_BASE_URL}/api/analytics/university/`, {
                                credentials: "include",
                            });
                            data = await dashRes.json();
                            break;
                        case 'universities':
                            // University admins can see all universities but filtered
                            const uniRes = await fetch(`${API_BASE_URL}/api/universities/`, {
                                credentials: "include",
                            });
                            data = await uniRes.json();
                            break;
                        case 'evaluations':
                            const evalRes = await fetch(`${API_BASE_URL}/api/prompts/evaluations/`, {
                                credentials: "include",
                            });
                            data = await evalRes.json();
                            break;
                    }
                }
                if (data && data.success) {
                    setTabData(data);
                }
            }
            catch (error) {
                console.error("Failed to load tab data:", error);
            }
            finally {
                setLoading(false);
            }
        };
        loadTabData();
    }, [selectedTab, currentUser]);
    // Handle row action (approve/reject)
    const handleRowAction = (id, action) => {
        setConfirmModal({ show: true, id, action });
    };
    const confirmAction = async () => {
        const { show, id, action: act } = confirmModal;
        if (!show)
            return;
        setConfirmModal({ show: false, id: null, action: '' });
        try {
            const res = await fetch(`${API_BASE_URL}/api/admin/confirm-action/`, {
                method: "POST",
                credentials: "include",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ id, action: act }),
            });
            const data = await res.json();
            if (data.success) {
                queryClient.invalidateQueries({ queryKey: ['admin-data'] });
                // Refresh the current tab
                const currentTabKey = Object.keys(tabs.find(t => t.key === selectedTab) || {}).pop();
                // Reload by re-fetching
                window.location.reload();
            }
            else {
                alert(data.error || "Action failed");
            }
        }
        catch (error) {
            alert("Failed to perform action");
        }
    };
    if (loading || !currentUser) {
        return _jsx("div", { className: "center", children: _jsx(Spinner, { size: "large" }) });
    }
    if (!tabData) {
        return _jsx("div", { children: "Loading dashboard..." });
    }
    return (_jsxs("div", { className: "admin-dashboard", children: [_jsxs("header", { className: "admin-header", children: [_jsxs("div", { className: "header-left", children: [_jsxs("h1", { children: [_jsx(Shield, { className: "icon" }), " NSCT AI Platform"] }), _jsxs(Typography.Paragraph, { children: ["Welcome, ", currentUser.get_full_name || currentUser.username] })] }), _jsxs("div", { className: "header-right", children: [_jsx(Badge, { type: "dot", dot: true }), _jsxs(Dropdown, { children: [_jsx(DropdownTrigger, { children: "Profile" }), _jsxs(DropdownMenu, { children: [_jsx(Dropdown.Item, { onClick: () => alert('View Profile'), children: "Profile" }), _jsx(Dropdown.Item, { onClick: () => alert('Settings'), children: "Settings" }), _jsx(Dropdown.Divider, {}), _jsx(Dropdown.Item, { onClick: () => window.location.href = '/logout', children: "Logout" })] })] })] })] }), _jsxs("div", { className: "main-content", children: [_jsxs("aside", { className: "sidebar", children: [_jsx("div", { className: "sidebar-header", children: _jsx("h3", { children: "Navigation" }) }), _jsx("nav", { children: _jsx("ul", { children: tabs.map((tab) => {
                                        // Check if user has access to this tab
                                        const hasAccess = currentUser.role === 'super_admin' ||
                                            (currentUser.role === 'university_admin' && tab.key !== 'universities') ||
                                            (currentUser.role === 'student' && tab.key === 'dashboard');
                                        const isActive = selectedTab === tab.key;
                                        return (_jsx("li", { className: isActive ? 'active' : '', children: _jsxs("a", { onClick: () => setSelectedTab(tab.key), className: isActive ? 'nav-link active' : 'nav-link', children: [_jsx(tab.icon, {}), _jsx("span", { children: tab.label })] }) }, tab.key));
                                    }) }) })] }), _jsxs("main", { className: "main-content-area", children: [_jsxs("div", { className: "page-header", children: [_jsx("h2", { children: tabs.find(t => t.key === selectedTab)?.label || 'Dashboard' }), _jsx(Typography.Paragraph, { children: "Administration Panel" })] }), selectedTab === 'dashboard' && (_jsxs("div", { className: "dashboard-stats", children: [currentUser.role === 'super_admin' && tabData.aggregates && (_jsxs("div", { className: "stat-card", children: [_jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Total Students:" }), " ", tabData.aggregates.total_students] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Total Exams:" }), " ", tabData.aggregates.total_examinations] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Average Percentage:" }), " ", tabData.aggregates.average_percentage.toFixed(2), "%"] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Top Performers:" }), " ", tabData.aggregates.top_performers?.length || 0] })] })), currentUser.role === 'university_admin' && tabData.aggregates && (_jsxs("div", { className: "stat-card", children: [_jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Students:" }), " ", tabData.aggregates.total_students] }), _jsxs(Typography.Paragraph, { children: [_jsx("strong", { children: "Exams:" }), " ", tabData.aggregates.total_examinations] })] }))] })), selectedTab === 'universities' && (_jsx(UniversitiesTable, { data: tabData.universities || [], onDelete: handleRowAction, userRole: currentUser.role })), selectedTab === 'departments' && (_jsx(DepartmentsTable, { data: tabData.departments || [], onDelete: handleRowAction, userRole: currentUser.role })), selectedTab === 'programs' && (_jsx(ProgramsTable, { data: tabData.programs || [], onDelete: handleRowAction, userRole: currentUser.role })), selectedTab === 'subjects' && (_jsx(SubjectsTable, { data: tabData.subjects || [], onDelete: handleRowAction, userRole: currentUser.role })), selectedTab === 'syllabus' && (_jsx(SyllabusManagement, { data: tabData.syllabusUploads || [], userRole: currentUser.role })), selectedTab === 'questions' && (_jsx(QuestionsManagement, { data: tabData.questions || [], onAction: handleRowAction, userRole: currentUser.role })), selectedTab === 'exams' && (_jsx(ExaminationsTable, { data: tabData.examinations || [], userRole: currentUser.role })), selectedTab === 'evaluations' && (_jsx(EvaluationsTable, { data: tabData.evaluations || [], userRole: currentUser.role })), selectedTab === 'analytics' && (_jsx(UniversityAnalytics, { data: tabData.aggregates, userRole: currentUser.role }))] })] })] }));
};
export default AdminDashboard;
