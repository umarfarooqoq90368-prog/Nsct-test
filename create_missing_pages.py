import os

frontend = r'D:\New folder (2)\Nsct test\frontend'
pages = os.path.join(frontend, 'src', 'pages')

# Create missing directories with minimal page files
dirs_to_create = {
    'auth': ['ForgotPasswordPage.tsx', 'RegisterPage.tsx'],
    'student': ['Dashboard.tsx'],
    'profile': ['StudentProfile.tsx'],
    'study-center': ['StudyCenter.tsx', 'SubjectDetails.tsx'],
    'mcq-practice': ['MCQPractice.tsx'],
    'settings': ['SettingsPage.tsx'],
}

# LandingPage should be at the pages root
landing_path = os.path.join(frontend, 'src', 'pages', 'LandingPage.tsx')

created = []

# Create LandingPage at pages root level
if not os.path.exists(landing_path):
    with open(landing_path, 'w') as f:
        f.write('''import React from "react"
import { Row } from 'react-bootstrap'

const LandingPage: React.FC = () => {
  return (
    <div>
      <Row>Landing Page</Row>
    </div>
  )
}
export default LandingPage
''')
    created.append('LandingPage.tsx')
    print('Created: LandingPage.tsx at pages root')

# Create missing directories and files
for dir_name, files in dirs_to_create.items():
    dir_path = os.path.join(pages, dir_name)
    os.makedirs(dir_path, exist_ok=True)
    
    for file_name in files:
        file_path = os.path.join(dir_path, file_name)
        if not os.path.exists(file_path):
            # Determine the type of page to create
            base_name = file_name.replace('.tsx', '')
            
            template = None
            if 'ForgotPassword' in base_name:
                template = '''import React from "react"
import { Input } from 'react-bootstrap'
import { Button } from 'react-bootstrap'

const ForgotPasswordPage: React.FC = () => {
  return (
    <div>
      <h2>Forgot Password</h2>
      <Input.Group>
        <Input placeholder="Email" />
        <Button type="primary">Send Reset Link</Button>
      </Input.Group>
    </div>
  )
}
export default ForgotPasswordPage
'''
            elif 'RegisterPage' in base_name:
                template = '''import React from "react"
import { Input } from 'react-bootstrap'
import { Input.Password } from 'react-bootstrap'
import { Button } from 'react-bootstrap'

const RegisterPage: React.FC = () => {
  return (
    <div>
      <h2>Register</h2>
      <Input.Group>
        <Input placeholder="Username" />
        <Input.Password placeholder="Password" />
        <Button type="primary">Create Account</Button>
      </Input.Group>
    </div>
  )
}
export default RegisterPage
'''
            elif 'Dashboard' in base_name:
                template = '''import React from "react"
import { Row } from 'react-bootstrap'

const StudentDashboard: React.FC = () => {
  return (
    <div>
      <Row>Student Dashboard</Row>
    </div>
  )
}
export default StudentDashboard
'''
            elif 'StudentProfile' in base_name:
                template = '''import React from "react"
import { Row } from 'react-bootstrap'

const StudentProfile: React.FC = () => {
  return (
    <div>
      <Row>Student Profile</Row>
    </div>
  )
}
export default StudentProfile
'''
            elif 'StudyCenter' in base_name:
                template = '''import React from "react"
import { Row } from 'react-bootstrap'

const StudyCenter: React.FC = () => {
  return (
    <div>
      <Row>Study Center</Row>
    </div>
  )
}
export default StudyCenter
'''
            elif 'SubjectDetails' in base_name:
                template = '''import React from "react"
import { Row } from 'react-bootstrap'

const SubjectDetails: React.FC = () => {
  return (
    <div>
      <Row>Subject Details</Row>
    </div>
  )
}
export default SubjectDetails
'''
            elif 'MCQPractice' in base_name:
                template = '''import React from "react"
import { Row } from 'react-bootstrap'

const MCQPractice: React.FC = () => {
  return (
    <div>
      <Row>MCQ Practice</Row>
    </div>
  )
}
export default MCQPractice
'''
            elif 'SettingsPage' in base_name:
                template = '''import React from "react"
import { Row } from 'react-bootstrap'

const SettingsPage: React.FC = () => {
  return (
    <div>
      <Row>Settings</Row>
    </div>
  )
}
export default SettingsPage
'

            if template:
                with open(file_path, 'w') as f:
                    f.write(template)
                created.append(f'{dir_name}/{file_name}')
                print(f'Created: {file_path}')

print()
print(f'Created {len(created)} new page files:')
for c in created:
    print(f'  {c}')