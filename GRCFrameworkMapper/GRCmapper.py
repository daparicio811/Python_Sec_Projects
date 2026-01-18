from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)

# Control Database
CONTROL_DATABASE = {
    'access control': {
        'SOC2': [
            {
                'id': 'CC6.1',
                'name': 'Logical and Physical Access Controls',
                'objective': 'The entity implements logical access security software, infrastructure, and architectures over protected information assets to protect them from security events to meet the entity objectives.',
                'description': 'The entity restricts logical access to information assets, including hardware, data, software, administrative authorities, mobile devices, output, and offline elements through access control mechanisms.',
                'explanation': 'This means your organization must control who can access your systems and data. Think of it like having locks on doors - only people with the right keys (credentials) can enter specific rooms (systems).',
                'questions': [
                    'How do you ensure that only authorized personnel have access to systems and data?',
                    'What process do you use to grant, modify, and revoke user access?',
                    'How frequently do you review user access rights?',
                    'Do you have role-based access controls in place?',
                    'How do you track and monitor access to sensitive systems?'
                ]
            },
            {
                'id': 'CC6.2',
                'name': 'Authentication and Authorization',
                'objective': 'Prior to issuing system credentials and granting system access, the entity registers and authorizes new internal and external users whose access is administered by the entity.',
                'description': 'The entity has a formal user registration and authorization process that includes approval, establishment of credentials, and communication to users.',
                'explanation': 'Before anyone gets access to your systems, there should be a formal approval process. Like getting a security badge at work - you need manager approval, HR processing, and proper ID before you receive it.',
                'questions': [
                    'What is your process for approving new user accounts?',
                    'How do you verify the identity of users before granting access?',
                    'Who has authority to approve access requests?',
                    'How are new users informed of their access privileges and responsibilities?',
                    'Do you maintain records of access authorization approvals?'
                ]
            }
        ],
        'ISO27001': [
            {
                'id': 'A.9.1.1',
                'name': 'Access Control Policy',
                'objective': 'To limit access to information and information processing facilities.',
                'description': 'An access control policy shall be established, documented and reviewed based on business and information security requirements.',
                'explanation': 'Your company needs written rules about who can access what information and systems. Like a guidebook that explains the access rules for everyone in the organization.',
                'questions': [
                    'Do you have a documented access control policy?',
                    'When was the policy last reviewed and updated?',
                    'How is the access control policy communicated to employees?',
                    'Does the policy address both physical and logical access?',
                    'Who is responsible for maintaining the access control policy?'
                ]
            },
            {
                'id': 'A.9.2.1',
                'name': 'User Registration and De-registration',
                'objective': 'To ensure authorized user access and to prevent unauthorized access to systems and services.',
                'description': 'A formal user registration and de-registration process shall be implemented to enable assignment of access rights.',
                'explanation': 'There should be a standard process for adding new employees to systems when they join and removing them when they leave - just like issuing and collecting building keys.',
                'questions': [
                    'What is your process for registering new users?',
                    'How quickly are access rights removed when employees leave?',
                    'Do you have a checklist for user de-registration?',
                    'How do you handle access for contractors and temporary workers?',
                    'Who approves user registrations and de-registrations?'
                ]
            }
        ],
        'HITRUST': [
            {
                'id': '01.a',
                'name': 'Access Control Policy',
                'objective': 'Establish, document, and review an access control policy based on business and information security requirements.',
                'description': 'An access control policy is established, documented, and reviewed based on business and security requirements for each system and organization.',
                'explanation': 'Healthcare organizations must have clear written rules about who can access patient data and health systems, protecting privacy and security.',
                'questions': [
                    'Do you have an access control policy specific to protected health information (PHI)?',
                    'How does your policy address HIPAA requirements?',
                    'Is the policy reviewed annually or when significant changes occur?',
                    'How do you ensure compliance with the access control policy?',
                    'Does the policy cover mobile devices and remote access?'
                ]
            }
        ],
        'NIST_CSF': [
            {
                'id': 'PR.AC-1',
                'name': 'Identity and Access Management',
                'objective': 'Identities and credentials are issued, managed, verified, revoked, and audited for authorized devices, users and processes.',
                'description': 'The organization manages identities and credentials for users, processes, and devices to ensure only authorized access to systems and data.',
                'explanation': 'Your organization needs to control who (people and devices) can access your systems, similar to managing who has keys to your building and ensuring you take those keys back when someone leaves.',
                'questions': [
                    'How do you manage user identities across your organization?',
                    'What is your process for issuing and revoking credentials?',
                    'Do you have multi-factor authentication implemented?',
                    'How do you verify the identity of users requesting access?',
                    'Do you conduct regular audits of user accounts and credentials?'
                ]
            }
        ]
    },
    'audit logging': {
        'SOC2': [
            {
                'id': 'CC7.2',
                'name': 'System Monitoring',
                'objective': 'The entity monitors system components and the operation of those components for anomalies that are indicative of malicious acts, natural disasters, and errors affecting the entity ability to meet its objectives.',
                'description': 'The entity implements detection policies, procedures, and tools to identify anomalies in the operation or unusual activity on systems.',
                'explanation': 'Your systems should keep records of activities and watch for unusual behavior, like a security camera system that records everything and alerts you to suspicious activity.',
                'questions': [
                    'What systems and activities do you monitor and log?',
                    'How do you detect unusual or suspicious activity?',
                    'Who reviews security logs and how frequently?',
                    'Do you have automated alerting for security events?',
                    'How long do you retain audit logs?'
                ]
            }
        ],
        'ISO27001': [
            {
                'id': 'A.12.4.1',
                'name': 'Event Logging',
                'objective': 'To record events and generate evidence.',
                'description': 'Event logs recording user activities, exceptions, faults and information security events shall be produced, kept and regularly reviewed.',
                'explanation': 'Your systems should keep a record book of important activities - who did what and when - so you can review what happened if there are problems.',
                'questions': [
                    'What types of events do you log?',
                    'Do your logs capture user activities, access attempts, and system changes?',
                    'How are logs protected from tampering or deletion?',
                    'Who has access to view audit logs?',
                    'Are logs reviewed regularly for security issues?'
                ]
            }
        ],
        'HITRUST': [
            {
                'id': '09.aa',
                'name': 'Audit Logging',
                'objective': 'Produce, keep, and regularly review event logs recording user activities, exceptions, faults, and information security events.',
                'description': 'Audit logs recording user activities, exceptions, and information security events are produced and kept for an organizationally-defined time period to assist in future investigations and access control monitoring.',
                'explanation': 'Healthcare systems must track who accesses patient records and what they do with them, creating an audit trail to protect patient privacy and detect inappropriate access.',
                'questions': [
                    'Do you log all access to electronic protected health information (ePHI)?',
                    'How long do you retain audit logs for HIPAA compliance?',
                    'Can you produce audit reports showing who accessed specific patient records?',
                    'Do you log both successful and failed access attempts?',
                    'How do you monitor for inappropriate access to patient data?'
                ]
            }
        ],
        'NIST_CSF': [
            {
                'id': 'DE.CM-1',
                'name': 'Network Monitoring',
                'objective': 'The network is monitored to detect potential cybersecurity events.',
                'description': 'The organization monitors network traffic and activities to detect anomalies and potential security events.',
                'explanation': 'Watching network traffic is like having security guards monitor who comes and goes from your building, helping you spot intruders or unusual behavior.',
                'questions': [
                    'What network monitoring tools do you use?',
                    'Do you monitor both internal and external network traffic?',
                    'How do you detect anomalous network behavior?',
                    'Are network logs centrally collected and analyzed?',
                    'What network events trigger security alerts?'
                ]
            }
        ]
    },
    'encryption': {
        'SOC2': [
            {
                'id': 'CC6.7',
                'name': 'Encryption of Data',
                'objective': 'The entity restricts the transmission, movement, and removal of information to authorized internal and external users and processes, and protects it during transmission, movement, or removal.',
                'description': 'The entity implements encryption and other protection methods to secure data in transit and at rest.',
                'explanation': 'Sensitive information should be scrambled (encrypted) so that if someone intercepts it, they cannot read it - like sending a message in a secret code.',
                'questions': [
                    'What data do you encrypt at rest and in transit?',
                    'What encryption standards and algorithms do you use?',
                    'How do you manage encryption keys?',
                    'Is encryption mandatory for all sensitive data?',
                    'How do you ensure encryption is properly implemented?'
                ]
            }
        ],
        'ISO27001': [
            {
                'id': 'A.10.1.1',
                'name': 'Policy on the Use of Cryptographic Controls',
                'objective': 'To ensure proper and effective use of cryptography to protect the confidentiality, authenticity and integrity of information.',
                'description': 'A policy on the use of cryptographic controls for protection of information shall be developed and implemented.',
                'explanation': 'Your organization needs a written policy on when and how to use encryption to protect information, like rules for when to use a safe versus a locked filing cabinet.',
                'questions': [
                    'Do you have a documented encryption policy?',
                    'What types of data require encryption?',
                    'What encryption standards are mandated by the policy?',
                    'How often is the cryptographic policy reviewed?',
                    'Who is responsible for implementing encryption controls?'
                ]
            }
        ],
        'HITRUST': [
            {
                'id': '10.a',
                'name': 'Cryptographic Controls Policy',
                'objective': 'Develop and implement a policy on the use of cryptographic controls for protection of covered information.',
                'description': 'A policy on the use of cryptographic controls for protection of covered information is developed and implemented, including encryption of ePHI.',
                'explanation': 'Healthcare organizations must encrypt patient data both when it is stored and when it is sent to protect privacy, especially for information sent over the internet or stored on mobile devices.',
                'questions': [
                    'Do you encrypt all electronic protected health information (ePHI)?',
                    'What encryption methods do you use for ePHI at rest and in transit?',
                    'How do you handle encryption for mobile devices with patient data?',
                    'Is encryption used for email containing patient information?',
                    'How do you ensure HIPAA-compliant encryption?'
                ]
            }
        ],
        'NIST_CSF': [
            {
                'id': 'PR.DS-1',
                'name': 'Data-at-Rest Protection',
                'objective': 'Data-at-rest is protected.',
                'description': 'The organization implements encryption and other controls to protect data stored on systems, databases, and storage devices.',
                'explanation': 'Information stored on computers and servers should be encrypted so that if someone steals a hard drive or gains unauthorized access, they cannot read the data.',
                'questions': [
                    'What data do you classify as requiring encryption at rest?',
                    'What storage systems use encryption?',
                    'How do you encrypt databases containing sensitive information?',
                    'Are laptops and mobile devices encrypted?',
                    'How do you verify encryption is working properly?'
                ]
            }
        ]
    },
    'vulnerability management': {
        'SOC2': [
            {
                'id': 'CC7.1',
                'name': 'Vulnerability Detection and Management',
                'objective': 'To detect, prevent, or mitigate security events, the entity implements detection and monitoring procedures to identify anomalies and potential vulnerabilities.',
                'description': 'The entity uses vulnerability scanning tools and processes to identify, assess, and remediate vulnerabilities in systems and applications.',
                'explanation': 'Your organization should regularly scan systems for weaknesses and fix them before attackers can exploit them - like checking your house for unlocked windows and broken locks.',
                'questions': [
                    'How frequently do you scan for vulnerabilities?',
                    'What tools do you use for vulnerability scanning?',
                    'How do you prioritize vulnerabilities for remediation?',
                    'What is your target timeframe for patching critical vulnerabilities?',
                    'How do you track vulnerability remediation efforts?'
                ]
            }
        ],
        'ISO27001': [
            {
                'id': 'A.12.6.1',
                'name': 'Management of Technical Vulnerabilities',
                'objective': 'To prevent exploitation of technical vulnerabilities.',
                'description': 'Information about technical vulnerabilities of information systems being used shall be obtained in a timely fashion, the organization exposure to such vulnerabilities evaluated and appropriate measures taken.',
                'explanation': 'You need to stay informed about security weaknesses in your systems, evaluate how they might affect you, and take action to fix them promptly.',
                'questions': [
                    'How do you stay informed about new vulnerabilities?',
                    'Do you subscribe to security advisories and threat feeds?',
                    'What is your process for assessing vulnerability impact?',
                    'How do you prioritize which vulnerabilities to address first?',
                    'Do you have metrics on time-to-remediate vulnerabilities?'
                ]
            }
        ],
        'HITRUST': [
            {
                'id': '10.m',
                'name': 'Technical Vulnerability Management',
                'objective': 'Obtain timely information about technical vulnerabilities and evaluate exposure to such vulnerabilities.',
                'description': 'Information about technical vulnerabilities of information systems in use is obtained, the organization exposure to such vulnerabilities is evaluated, and appropriate measures are taken to address the associated risk.',
                'explanation': 'Healthcare systems must quickly identify and fix security weaknesses to protect patient data from potential breaches.',
                'questions': [
                    'How do you identify vulnerabilities in systems containing ePHI?',
                    'Do you perform regular vulnerability assessments?',
                    'What is your remediation timeline for critical vulnerabilities?',
                    'How do you handle vulnerabilities in medical devices?',
                    'Do you coordinate with vendors for vulnerability patches?'
                ]
            }
        ],
        'NIST_CSF': [
            {
                'id': 'DE.CM-8',
                'name': 'Vulnerability Scans',
                'objective': 'Vulnerability scans are performed.',
                'description': 'The organization conducts regular vulnerability scans to identify security weaknesses in systems and applications.',
                'explanation': 'Regularly checking your systems for security weaknesses is like getting regular health checkups - you want to find and fix problems before they become serious.',
                'questions': [
                    'How often do you perform vulnerability scans?',
                    'Do you scan all systems including production environments?',
                    'Are scans performed by automated tools or manual assessments?',
                    'How do you validate scan results?',
                    'Do you perform both authenticated and unauthenticated scans?'
                ]
            }
        ]
    },
    'incident response': {
        'SOC2': [
            {
                'id': 'CC7.4',
                'name': 'Incident Response',
                'objective': 'The entity responds to identified security incidents by executing a defined incident response program to understand, contain, remediate, and communicate security incidents, as appropriate.',
                'description': 'The entity has implemented procedures to respond to security incidents, including identification, analysis, containment, eradication, and recovery.',
                'explanation': 'When security problems occur, there should be a clear plan for how to respond - like having a fire drill plan that everyone knows and practices.',
                'questions': [
                    'Do you have a documented incident response plan?',
                    'Who are the members of your incident response team?',
                    'How do you classify and prioritize security incidents?',
                    'How frequently do you test your incident response procedures?',
                    'What is your process for post-incident review and improvement?'
                ]
            }
        ],
        'ISO27001': [
            {
                'id': 'A.16.1.1',
                'name': 'Responsibilities and Procedures',
                'objective': 'To ensure a consistent and effective approach to the management of information security incidents.',
                'description': 'Management responsibilities and procedures shall be established to ensure a quick, effective, and orderly response to information security incidents.',
                'explanation': 'Clear responsibilities and step-by-step procedures for handling security incidents ensure everyone knows their role when problems occur.',
                'questions': [
                    'Have you assigned roles and responsibilities for incident response?',
                    'Are incident response procedures documented and accessible?',
                    'Do employees know how to report security incidents?',
                    'Is there 24/7 availability for incident response?',
                    'How do you ensure incident response procedures are followed?'
                ]
            }
        ],
        'HITRUST': [
            {
                'id': '11.a',
                'name': 'Incident Response Procedures',
                'objective': 'Establish procedures to respond to security incidents affecting covered information.',
                'description': 'Management responsibilities and procedures are established to ensure a quick, effective, and orderly response to information security incidents involving covered information.',
                'explanation': 'Healthcare organizations must have rapid response procedures for incidents involving patient data breaches to meet HIPAA requirements and protect patients.',
                'questions': [
                    'Do you have procedures for responding to ePHI breaches?',
                    'How do you determine if a breach requires notification under HIPAA?',
                    'What is your timeline for breach notification?',
                    'How do you document breach incidents for regulatory reporting?',
                    'Do you have legal counsel involved in breach response?'
                ]
            }
        ],
        'NIST_CSF': [
            {
                'id': 'RS.RP-1',
                'name': 'Response Plan Execution',
                'objective': 'Response plan is executed during or after an incident.',
                'description': 'The organization executes its incident response plan during or after a cybersecurity incident.',
                'explanation': 'When a security incident happens, your team should follow the established response plan to handle it effectively and minimize damage.',
                'questions': [
                    'Do you have an incident response plan in place?',
                    'How do you activate the incident response plan?',
                    'Who has authority to declare an incident?',
                    'Are response procedures documented and tested?',
                    'How do you coordinate response activities across teams?'
                ]
            }
        ]
    }
}

@app.route('/')
def index():
    categories = list(CONTROL_DATABASE.keys())
    return render_template('index.html', categories=categories)

@app.route('/search', methods=['POST'])
def search():
    category = request.form.get('category', '').lower().strip()
    
    if category in CONTROL_DATABASE:
        return jsonify({
            'success': True,
            'category': category,
            'controls': CONTROL_DATABASE[category]
        })
    else:
        return jsonify({
            'success': False,
            'category': category,
            'message': 'Category not found. Try one of the available categories.'
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)