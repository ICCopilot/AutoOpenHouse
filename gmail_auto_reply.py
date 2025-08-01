#!/usr/bin/env python3
"""
Gmail Auto-Reply for Property Inquiries and Applications (Unread Emails Only)

This script searches for unread Gmail emails containing:
1. 'requesting information about' - replies with Open House templates
2. 'requesting an application about/for' - replies with Open House templates
"""

import os
import json
import base64
import re
from datetime import datetime
from typing import List, Dict, Optional, Tuple

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.modify'
]

class GmailAutoReply:
    def __init__(self, credentials_file='credentials.json'):
        self.credentials_file = credentials_file
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Gmail API"""
        creds = None
        token_file = 'token.json'
        
        # Load existing token
        if os.path.exists(token_file):
            creds = Credentials.from_authorized_user_file(token_file, SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(f"Credentials file '{self.credentials_file}' not found")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=creds)
    
    def search_unread_emails(self, queries: List[str]) -> List[Dict]:
        """Search for unread emails matching any of the queries"""
        all_messages = []
        message_ids = set()  # To avoid duplicates
        
        try:
            for query in queries:
                # Add 'is:unread' to each query to only get unread emails
                unread_query = f"({query}) is:unread"
                
                results = self.service.users().messages().list(
                    userId='me', q=unread_query, maxResults=50
                ).execute()
                
                messages = results.get('messages', [])
                
                # Add messages, avoiding duplicates
                for message in messages:
                    if message['id'] not in message_ids:
                        all_messages.append(message)
                        message_ids.add(message['id'])
            
            return all_messages
        
        except HttpError as error:
            print(f'An error occurred while searching emails: {error}')
            return []
    
    def get_email_details(self, message_id: str) -> Optional[Dict]:
        """Get detailed information about an email"""
        try:
            message = self.service.users().messages().get(
                userId='me', id=message_id, format='full'
            ).execute()
            return message
        
        except HttpError as error:
            print(f'An error occurred while getting email details: {error}')
            return None
    
    def extract_email_info(self, message: Dict) -> Dict:
        """Extract relevant information from email message"""
        headers = message['payload'].get('headers', [])
        
        # Extract headers
        email_info = {
            'id': message['id'],
            'thread_id': message['threadId'],
            'subject': '',
            'from': '',
            'to': '',
            'date': '',
            'body': '',
            'snippet': message.get('snippet', ''),
            'labels': message.get('labelIds', [])
        }
        
        for header in headers:
            name = header['name'].lower()
            if name == 'subject':
                email_info['subject'] = header['value']
            elif name == 'from':
                email_info['from'] = header['value']
            elif name == 'to':
                email_info['to'] = header['value']
            elif name == 'date':
                email_info['date'] = header['value']
        
        # Extract body
        email_info['body'] = self.extract_body(message['payload'])
        
        return email_info
    
    def extract_body(self, payload: Dict) -> str:
        """Extract email body from payload"""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        body = base64.urlsafe_b64decode(data).decode('utf-8')
                        break
                elif part['mimeType'] == 'text/html' and not body:
                    data = part['body'].get('data', '')
                    if data:
                        body = base64.urlsafe_b64decode(data).decode('utf-8')
        else:
            if payload['mimeType'] == 'text/plain':
                data = payload['body'].get('data', '')
                if data:
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
        
        return body
    
    def classify_email_type(self, text: str) -> Tuple[str, Optional[str]]:
        """Classify email type and extract property address"""
        text_lower = text.lower()
        
        # Check for application requests first (both 'about' and 'for')
        if 'requesting an application about' in text_lower:
            property_address = self.extract_property_address(text, 'requesting an application about')
            return 'application', property_address
        elif 'requesting an application for' in text_lower:
            property_address = self.extract_property_address(text, 'requesting an application for')
            return 'application', property_address
        
        # Check for information requests
        elif 'requesting information about' in text_lower:
            property_address = self.extract_property_address(text, 'requesting information about')
            return 'information', property_address
        
        return 'unknown', None
    
    def extract_property_address(self, text: str, request_type: str) -> Optional[str]:
        """Extract property address from email text based on request type"""
        # Create patterns based on request type
        if request_type == 'requesting an application about':
            patterns = [
                r'requesting an application about[:\s]*([^\n\r.]+)',
                r'application about[:\s]*([^\n\r.]+)',
                r'(?:application about|apply for)[:\s]*([^\n\r.]+(?:Ave|Avenue|Street|St|Road|Rd|Drive|Dr|Boulevard|Blvd|Lane|Ln|Way|Place|Pl|Court|Ct)[^\n\r.]*)',
            ]
        elif request_type == 'requesting an application for':
            patterns = [
                r'requesting an application for[:\s]*([^\n\r.]+)',
                r'application for[:\s]*([^\n\r.]+)',
                r'(?:application for|apply for)[:\s]*([^\n\r.]+(?:Ave|Avenue|Street|St|Road|Rd|Drive|Dr|Boulevard|Blvd|Lane|Ln|Way|Place|Pl|Court|Ct)[^\n\r.]*)',
            ]
        else:  # requesting information about
            patterns = [
                r'requesting information about[:\s]*([^\n\r.]+)',
                r'information about[:\s]*([^\n\r.]+)',
                r'(?:about|regarding)[:\s]*([^\n\r.]+(?:Ave|Avenue|Street|St|Road|Rd|Drive|Dr|Boulevard|Blvd|Lane|Ln|Way|Place|Pl|Court|Ct)[^\n\r.]*)',
            ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                address = match.group(1).strip()
                # Clean up the address
                address = re.sub(r'["\']', '', address)  # Remove quotes
                address = re.sub(r'\s+', ' ', address)   # Normalize whitespace
                address = address.rstrip('.,!?')        # Remove trailing punctuation
                return address
        
        return None
    
    def is_reply_email(self, subject: str, body: str) -> bool:
        """Check if this is a reply email (should be ignored)"""
        reply_indicators = [
            subject.lower().startswith('re:'),
            subject.lower().startswith('fwd:'),
            'wrote:' in body.lower(),
            'on ' in body.lower() and 'wrote:' in body.lower(),
            '>' in body,  # Common reply formatting
        ]
        
        return any(reply_indicators)
    
    def get_gmail_templates(self) -> List[Dict]:
        """Get all saved Gmail templates"""
        try:
            # Get all drafts (Gmail templates are stored as drafts with specific labels)
            results = self.service.users().drafts().list(
                userId='me', maxResults=100
            ).execute()
            
            drafts = results.get('drafts', [])
            templates = []
            
            for draft in drafts:
                # Get full draft details
                draft_details = self.service.users().drafts().get(
                    userId='me', id=draft['id'], format='full'
                ).execute()
                
                message = draft_details.get('message', {})
                headers = message.get('payload', {}).get('headers', [])
                
                # Extract subject to identify templates
                subject = ''
                for header in headers:
                    if header['name'].lower() == 'subject':
                        subject = header['value']
                        break
                
                # Extract body
                body = self.extract_body(message.get('payload', {}))
                
                templates.append({
                    'id': draft['id'],
                    'subject': subject,
                    'body': body,
                    'message_id': message.get('id', '')
                })
            
            return templates
            
        except HttpError as error:
            print(f'An error occurred while getting templates: {error}')
            return []
    
    def find_matching_template(self, property_address: str, email_type: str) -> Optional[Dict]:
        """Find a Gmail template that matches the property address (using Open House templates for both types)"""
        templates = self.get_gmail_templates()
        
        if not templates:
            print("No Gmail templates found")
            return None
        
        # Clean up property address for matching
        clean_address = self.clean_address_for_matching(property_address)
        
        print(f"Looking for Open House template matching: {clean_address}")
        
        # First priority: Find exact address match in template subject line
        exact_matches = []
        for template in templates:
            template_subject = template['subject'].lower()
            template_body = template['body'].lower()
            
            # Check if it's an Open House template
            if any(keyword in f"{template_subject} {template_body}" for keyword in 
                  ['open house', 'viewing', 'showing', 'visit']):
                
                # Check for exact address match in subject (most reliable)
                if clean_address.lower() in template_subject:
                    exact_matches.append((template, 'subject_exact'))
                    print(f"Found exact subject match: {template['subject'][:50]}...")
                # Check for exact address match in body as backup
                elif clean_address.lower() in template_body:
                    exact_matches.append((template, 'body_exact'))
                    print(f"Found exact body match: {template['subject'][:50]}...")
        
        # Return the best exact match (prioritize subject matches)
        if exact_matches:
            # Sort by match type priority (subject_exact > body_exact)
            exact_matches.sort(key=lambda x: 0 if x[1] == 'subject_exact' else 1)
            best_match = exact_matches[0][0]
            print(f"Using exact match template: {best_match['subject'][:50]}...")
            return best_match
        
        # Second priority: Smart partial matching with apartment number priority
        print("No exact matches found, trying smart partial matching...")
        best_partial_match = None
        best_score = 0
        
        # Extract key components from the target address
        target_components = self.extract_address_components(clean_address)
        
        for template in templates:
            template_text = f"{template['subject']} {template['body']}".lower()
            
            # Check if it's an Open House template
            if any(keyword in template_text for keyword in 
                  ['open house', 'viewing', 'showing', 'visit']):
                
                # Calculate matching score
                score = self.calculate_address_match_score(target_components, template_text)
                
                if score > best_score and score >= 0.7:  # Require at least 70% match
                    best_score = score
                    best_partial_match = template
                    print(f"Found partial match (score: {score:.2f}): {template['subject'][:50]}...")
        
        if best_partial_match:
            print(f"Using best partial match: {best_partial_match['subject'][:50]}...")
            return best_partial_match
        
        print(f"No matching Open House template found for {property_address}")
        return None
    
    def extract_address_components(self, address: str) -> Dict[str, str]:
        """Extract key components from address for better matching"""
        components = {
            'street_number': '',
            'street_name': '',
            'apartment': '',
            'city': '',
            'state': '',
            'zip': ''
        }
        
        # Extract apartment/unit number (e.g., #2, #1, Apt 2, Unit 1)
        apt_match = re.search(r'#(\d+)|apt\s*(\d+)|unit\s*(\d+)', address.lower())
        if apt_match:
            components['apartment'] = apt_match.group(1) or apt_match.group(2) or apt_match.group(3)
        
        # Extract street number (first number in address)
        street_num_match = re.search(r'^(\d+)', address)
        if street_num_match:
            components['street_number'] = street_num_match.group(1)
        
        # Extract street name (words between number and apartment/city)
        street_match = re.search(r'^\d+\s+([^#,]+?)(?:\s+#|,|$)', address)
        if street_match:
            components['street_name'] = street_match.group(1).strip()
        
        # Extract city, state, zip
        location_match = re.search(r',\s*([^,]+),\s*([A-Z]{2})(?:,?\s*(\d{5}))?', address)
        if location_match:
            components['city'] = location_match.group(1)
            components['state'] = location_match.group(2)
            if location_match.group(3):
                components['zip'] = location_match.group(3)
        
        return components
    
    def calculate_address_match_score(self, target_components: Dict[str, str], template_text: str) -> float:
        """Calculate how well a template matches the target address components"""
        score = 0.0
        total_weight = 0.0
        
        # Weights for different components (apartment number is most important)
        weights = {
            'apartment': 0.4,      # Apartment number is critical
            'street_number': 0.25, # Street number is very important
            'street_name': 0.20,   # Street name is important
            'city': 0.10,          # City is moderately important
            'state': 0.03,         # State is less important
            'zip': 0.02            # ZIP is least important
        }
        
        for component, value in target_components.items():
            if value:  # Only check non-empty components
                weight = weights.get(component, 0.1)
                total_weight += weight
                
                # Special handling for apartment numbers
                if component == 'apartment':
                    # Look for exact apartment match (#2, #1, etc.)
                    if f"#{value}" in template_text or f"apt {value}" in template_text or f"unit {value}" in template_text:
                        score += weight
                        print(f"  ✓ Apartment #{value} matched exactly")
                    else:
                        print(f"  ✗ Apartment #{value} not found in template")
                else:
                    # For other components, check if they appear in template
                    if value.lower() in template_text:
                        score += weight
                        print(f"  ✓ {component.title()}: '{value}' matched")
                    else:
                        print(f"  ✗ {component.title()}: '{value}' not found")
        
        # Return normalized score (0.0 to 1.0)
        return score / total_weight if total_weight > 0 else 0.0
    
    def clean_address_for_matching(self, address: str) -> str:
        """Clean address string for better matching"""
        # Remove extra spaces and normalize
        cleaned = re.sub(r'\s+', ' ', address.strip())
        # Remove common punctuation that might interfere
        cleaned = re.sub(r'[,.]', '', cleaned)
        return cleaned
    
    def extract_address_parts(self, address: str) -> List[str]:
        """Extract key parts of an address for partial matching"""
        parts = []
        
        # Split by spaces and filter out small words
        words = address.split()
        for word in words:
            if len(word) > 2:  # Skip small words like 'St', '#', etc.
                parts.append(word)
        
        # Also add the full address
        parts.append(address)
        
        return parts
    
    def get_template_content(self, template: Dict, property_address: str) -> str:
        """Get the template content, cleaned and customized"""
        # Get the template body
        content = template['body']
        
        # Remove Instrument Capital references
        content = self.clean_template_content(content)
        
        return content
    
    def clean_template_content(self, content: str) -> str:
        """Remove unwanted content from template body while preserving formatting"""
        # Remove Instrument Capital references
        content = re.sub(r'\*Instrument Capital\*', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Instrument Capital', '', content, flags=re.IGNORECASE)
        content = re.sub(r'https://www\.instrumentcapital\.com', '', content, flags=re.IGNORECASE)
        content = re.sub(r'www\.instrumentcapital\.com', '', content, flags=re.IGNORECASE)
        content = re.sub(r'instrumentcapital\.com', '', content, flags=re.IGNORECASE)
        
        # Remove LeAnn Zhang references
        content = re.sub(r'LeAnn Zhang', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Leann Zhang', '', content, flags=re.IGNORECASE)
        content = re.sub(r'LeAnn', '', content, flags=re.IGNORECASE)
        content = re.sub(r'Leann', '', content, flags=re.IGNORECASE)
        
        # Remove the footer notice
        footer_pattern = r'\*Notice: The content, files, and messages contained in this email are\s*' + \
                        r'confidential and intended solely for the individual or entity to whom they\s*' + \
                        r'are addressed[^*]*\*'
        content = re.sub(footer_pattern, '', content, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL)
        
        # Also try a shorter version in case the text varies
        content = re.sub(r'\*Notice: The content[^*]*\*', '', content, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL)
        
        # Clean up extra whitespace and line breaks that might be left from removals
        content = re.sub(r'\n\s*\n\s*\n', '\n\n', content)  # Multiple empty lines to double
        content = re.sub(r'\s+\n', '\n', content)  # Trailing spaces before newlines
        content = re.sub(r'\n\s+', '\n', content)   # Leading spaces with following content
        
        # Clean up any lines that are now empty or contain only whitespace after removals
        lines = content.split('\n')
        cleaned_lines = []
        for line in lines:
            # If line becomes empty after our removals, skip it
            if line.strip():  # Keep non-empty lines
                cleaned_lines.append(line)
            elif len(cleaned_lines) > 0 and cleaned_lines[-1].strip():  # Keep one empty line for spacing
                cleaned_lines.append('')
        
        content = '\n'.join(cleaned_lines).strip()
        
        # Highlight first sentence of each paragraph
        content = self.highlight_first_sentences(content)
        
        return content
    
    def highlight_first_sentences(self, content: str) -> str:
        """Highlight the first sentence of each paragraph with bold formatting"""
        paragraphs = content.split('\n\n')
        processed_paragraphs = []
        
        for paragraph in paragraphs:
            if not paragraph.strip():
                processed_paragraphs.append(paragraph)
                continue
            
            # Find the first sentence in the paragraph
            # Look for sentence endings: . ! ? followed by space or end of string
            sentence_match = re.search(r'^([^.!?]*[.!?])\s*', paragraph.strip())
            
            if sentence_match:
                first_sentence = sentence_match.group(1)
                rest_of_paragraph = paragraph[len(sentence_match.group(0)):]
                
                # Make first sentence bold (using **bold** markdown-style formatting)
                highlighted_paragraph = f"**{first_sentence}** {rest_of_paragraph}"
                processed_paragraphs.append(highlighted_paragraph)
            else:
                # If no sentence ending found, treat the whole paragraph as one sentence
                if paragraph.strip():
                    processed_paragraphs.append(f"**{paragraph.strip()}**")
                else:
                    processed_paragraphs.append(paragraph)
        
        return '\n\n'.join(processed_paragraphs)
    
    
    def create_draft_reply(self, original_email: Dict, reply_body: str) -> bool:
        """Create a draft reply to the original email"""
        try:
            # Extract sender's email
            from_email = original_email['from']
            # Parse email address from "Name <email@domain.com>" format
            email_match = re.search(r'<([^>]+)>', from_email)
            if email_match:
                to_email = email_match.group(1)
            else:
                to_email = from_email
            
            # Create reply subject
            original_subject = original_email['subject']
            if not original_subject.lower().startswith('re:'):
                reply_subject = f"Re: {original_subject}"
            else:
                reply_subject = original_subject
            
            # Create message
            message = {
                'message': {
                    'threadId': original_email['thread_id'],
                    'raw': self.create_message_raw(
                        to_email, reply_subject, reply_body, original_email['id']
                    )
                }
            }
            
            # Create draft
            draft = self.service.users().drafts().create(
                userId='me', body=message
            ).execute()
            
            print(f"Draft created for email to {to_email} (Draft ID: {draft['id']})")
            return True, draft['id']
            
        except HttpError as error:
            print(f'An error occurred while creating draft: {error}')
            return False, None
    
    def send_draft(self, draft_id: str) -> bool:
        """Send a draft email"""
        try:
            sent_message = self.service.users().drafts().send(
                userId='me', body={'id': draft_id}
            ).execute()
            
            print(f"Draft {draft_id} sent successfully (Message ID: {sent_message['id']})")
            return True
            
        except HttpError as error:
            print(f'An error occurred while sending draft {draft_id}: {error}')
            return False
    
    def create_message_raw(self, to: str, subject: str, body: str, in_reply_to: str) -> str:
        """Create raw email message"""
        import email.mime.text
        import email.mime.multipart
        
        msg = email.mime.text.MIMEText(body)
        msg['to'] = to
        msg['subject'] = subject
        msg['In-Reply-To'] = in_reply_to
        msg['References'] = in_reply_to
        
        return base64.urlsafe_b64encode(msg.as_bytes()).decode()
    
    def mark_as_read(self, message_id: str) -> bool:
        """Mark an email as read after processing"""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except HttpError as error:
            print(f'An error occurred while marking email as read: {error}')
            return False
    
    def process_property_inquiries(self, send_mode=False):
        """Main method to process unread property inquiries and applications"""
        print("Searching for unread property emails...")
        
        # Search for both types of emails
        queries = [
            'requesting information about',
            'requesting an application about',
            'requesting an application for'
        ]
        
        messages = self.search_unread_emails(queries)
        
        if not messages:
            print("No unread property inquiry or application emails found.")
            return
        
        print(f"Found {len(messages)} unread emails.")
        
        processed_count = 0
        info_count = 0
        app_count = 0
        draft_ids = []  # Store draft IDs for potential sending
        
        for message in messages:
            email_details = self.get_email_details(message['id'])
            if not email_details:
                continue
            
            email_info = self.extract_email_info(email_details)
            
            print(f"\nProcessing email: {email_info['subject'][:60]}...")
            
            # Skip reply emails
            if self.is_reply_email(email_info['subject'], email_info['body']):
                print(f"Skipping reply email: {email_info['subject']}")
                continue
            
            # Classify email and extract property address
            full_text = f"{email_info['subject']} {email_info['body']} {email_info['snippet']}"
            email_type, property_address = self.classify_email_type(full_text)
            
            if property_address and email_type != 'unknown':
                print(f"Found {email_type} request for property: {property_address}")
                
                # Find matching Gmail template (using Open House templates for both types)
                template = self.find_matching_template(property_address, email_type)
                
                if template:
                    template_content = self.get_template_content(template, property_address)
                    
                    # Create draft reply
                    success, draft_id = self.create_draft_reply(email_info, template_content)
                    if success:
                        processed_count += 1
                        if email_type == 'information':
                            info_count += 1
                        else:
                            app_count += 1
                        
                        if send_mode and draft_id:
                            draft_ids.append(draft_id)
                        
                        print(f"✓ Created Open House draft for {property_address} ({email_type} request)")
                        print(f"  Using template: {template['subject'][:40]}...")
                        
                        # Mark original email as read after processing
                        if self.mark_as_read(email_info['id']):
                            print(f"  ✓ Marked original email as read")
                        else:
                            print(f"  ⚠ Warning: Could not mark email as read")
                    else:
                        print(f"✗ Failed to create draft for {property_address}")
                else:
                    print(f"✗ No matching Open House template found for {property_address}")
                    print("  Please create a Gmail template that contains the property address")
            else:
                print(f"Could not classify or extract property address from: {email_info['subject']}")
        
        print(f"\n{'='*60}")
        print(f"Processing complete!")
        print(f"Created {processed_count} draft replies from {len(messages)} unread emails:")
        print(f"  • {info_count} Information requests (Open House replies)")
        print(f"  • {app_count} Application requests (Open House replies)")
        
        # If send mode is enabled, send all the drafts
        if send_mode and draft_ids:
            print(f"\nSending {len(draft_ids)} draft replies...")
            sent_count = 0
            for draft_id in draft_ids:
                if self.send_draft(draft_id):
                    sent_count += 1
                    print(f"  ✓ Sent draft {draft_id}")
                else:
                    print(f"  ✗ Failed to send draft {draft_id}")
            
            print(f"\nSent {sent_count} out of {len(draft_ids)} draft replies.")
        
        print(f"{'='*60}")

def get_user_choice():
    """Get user's choice for draft or send mode"""
    print("\n" + "="*60)
    print("EMAIL PROCESSING MODE")
    print("="*60)
    print("Choose how to handle replies:")
    print("  [1] Create drafts only (default - safer option)")
    print("  [2] Automatically send replies after processing")
    print("")
    
    while True:
        try:
            choice = input("Enter your choice (1 or 2): ").strip()
            
            if choice == "" or choice == "1":
                print("\n✓ Selected: Create drafts only")
                print("  → Replies will be saved as drafts for your review")
                return False  # Draft mode
            elif choice == "2":
                print("\n⚠ Selected: Automatically send replies")
                confirm = input("Are you sure you want to automatically send emails? (y/N): ").strip().lower()
                if confirm in ['y', 'yes']:
                    print("  → Replies will be sent automatically after processing")
                    return True  # Send mode
                else:
                    print("  → Switching back to draft mode for safety")
                    return False
            else:
                print("Please enter 1 or 2.")
                
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            exit(0)
        except Exception as e:
            print(f"Invalid input: {e}. Please try again.")

def main():
    """Main function"""
    try:
        print("Gmail Auto-Reply for Property Inquiries & Applications")
        print("Processing unread emails only...")
        
        # Get user's choice for processing mode
        send_mode = get_user_choice()
        
        print("-" * 50)
        
        # Initialize the Gmail auto-reply system
        gmail_reply = GmailAutoReply()
        
        # Process property inquiries and applications
        gmail_reply.process_property_inquiries(send_mode=send_mode)
        
    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Make sure 'credentials.json' is in the current directory.")
        print("\nTo get credentials.json:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing one")
        print("3. Enable Gmail API")
        print("4. Create credentials (OAuth 2.0 Client ID)")
        print("5. Download the credentials file as 'credentials.json'")
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == '__main__':
    main()
