# Gmail Auto-Reply for Real Estate

An intelligent Gmail automation script designed specifically for real estate professionals to automatically respond to property inquiries and rental applications.

## 🏠 Features

### Gmail Auto-Reply (`gmail_auto_reply.py`)
- **Automated responses** for property inquiries and rental applications
- **Smart detection** of inquiry types:
  - Information requests ("requesting information about...")
  - Application requests ("requesting an application about/for...")
- **Property address extraction** from email content
- **Customizable templates** for different response types
- **Unread email processing** to avoid duplicate responses
- **Professional email templates** with contact information
- **Intelligent pattern matching** for accurate classification

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Google Cloud Project with Gmail API enabled
- Gmail account

### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd AutoOpenHouse

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Google API Setup
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Gmail API
4. Create credentials (OAuth 2.0 Client ID) for a Desktop application
5. Download the credentials file and save as `credentials.json` in the project directory

### 3. First Run Authentication
```bash
python gmail_auto_reply.py
```
- The script will open a browser window for OAuth authentication
- Grant the necessary permissions
- The authentication token will be saved for future use

## 📖 Usage

### Auto-Reply for Property Inquiries
```bash
python gmail_auto_reply.py
```
The script will:
- Search for unread emails with property inquiry keywords
- Extract property addresses from email content
- Send appropriate auto-reply templates
- Mark processed emails to avoid duplicates

## 🔧 Configuration

### Creating Gmail Templates for Open House Properties

Before running the auto-reply script, create Gmail templates for each property you manage:

1. **Enable Gmail Templates:**
   - Go to [Gmail](https://mail.google.com) and click the gear icon → **See all settings**
   - Navigate to the **Advanced** tab
   - Find **Templates** and select **Enable**
   - Click **Save Changes**

2. **Create Property-Specific Templates:**
   - Click **Compose** to create a new email
   - Write your Open House response content for a specific property:
     ```
     Subject: Open House Information - [Property Address]
     
     Thank you for your interest in [Property Address]!
     
     Open House Details:
     📅 Date: [Date]
     ⏰ Time: [Time]
     📍 Address: [Full Address]
     
     Property Highlights:
     • [Feature 1]
     • [Feature 2]
     • [Feature 3]
     
     Please feel free to contact me with any questions.
     
     Best regards,
     [Your Name]
     [Your Contact Information]
     ```
   - Click the three dots (More options) → **Templates** → **Save draft as template** → **Save as new template**
   - Name it clearly: "Open House - [Property Address]"

3. **Template Naming Convention:**
   - Use consistent naming that matches your property addresses
   - Example: "Open House - 123 Main St" for property at 123 Main Street
   - The script will match extracted addresses to template names

4. **How the Auto-Reply Works:**
   - Script detects property inquiry emails
   - Extracts the property address from the email content
   - Matches the address to your corresponding Gmail template
   - Automatically sends the template as a reply
   - Marks the original email as processed to avoid duplicates

### Auto-Reply Templates (Code Level)
For advanced customization, edit the templates in `gmail_auto_reply.py`:
- Modify `get_information_reply_template()` for info requests
- Modify `get_application_reply_template()` for application requests
- Customize email signatures and contact information

### Search Patterns
Adjust search patterns in `gmail_auto_reply.py`:
- Modify `search_unread_emails()` queries
- Update `classify_email_type()` patterns
- Add new inquiry types as needed

### Response Customization
- Update property management contact information
- Modify response tone and messaging
- Add or remove inquiry types based on your needs
- Configure email signature and branding

## 📁 File Structure
```
AutoOpenHouse/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── gmail_auto_reply.py       # Auto-reply automation
├── setup.py                  # Installation script
├── quick_setup.sh            # Quick setup script
├── credentials.json.example  # Template for credentials file
├── LICENSE                   # MIT License
├── credentials.json          # Google API credentials (you create this)
├── token.json               # OAuth token (auto-generated)
└── .gitignore               # Git ignore file
```

## 🔒 Security Notes

### Sensitive Files (NOT in repository)
- `credentials.json` - Your Google API credentials
- `token.json` - OAuth authentication token
- `token.pickle` - Legacy token format

### Permissions Required
- **Gmail API**: Read, compose, and modify emails

### Data Privacy
- All processing happens locally on your machine
- No data is sent to external servers except Google's APIs
- Credentials are stored locally and encrypted by Google's OAuth system

## 🛠️ Development

### Adding New Features
1. Fork the repository
2. Create a feature branch
3. Add your functionality
4. Test thoroughly with a test Gmail account
5. Submit a pull request

### Testing
- Use a separate Gmail account for testing
- Be cautious with deletion operations
- Always test auto-reply templates before production use

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

- Test all scripts with non-production data first
- Be careful with deletion operations
- Review auto-reply templates before enabling automation
- Monitor script behavior and adjust as needed
- Use at your own risk - the authors are not responsible for any data loss

## 🤝 Contributing

Contributions are welcome! Please:
1. Read the code and understand the functionality
2. Test your changes thoroughly
3. Follow the existing code style
4. Add documentation for new features
5. Submit pull requests with clear descriptions

## 📞 Support

For issues and questions:
1. Check the existing GitHub issues
2. Create a new issue with detailed information
3. Include error messages and system information
4. Describe steps to reproduce the problem

---

**Happy Automating! 🏠📧**
