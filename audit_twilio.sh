#!/bin/bash

# Twilio Account Audit Script
# Run this after: twilio login

echo "================================================================================"
echo "📞 TWILIO ACCOUNT AUDIT"
echo "================================================================================"
echo ""

# Check if logged in
echo "🔐 Checking Twilio authentication..."
twilio profiles:list
echo ""

# List all phone numbers
echo "================================================================================"
echo "📱 ALL PHONE NUMBERS"
echo "================================================================================"
twilio phone-numbers:list --no-limit
echo ""

# List WhatsApp-enabled numbers specifically
echo "================================================================================"
echo "💬 WHATSAPP-ENABLED PHONE NUMBERS"
echo "================================================================================"
echo "Searching for WhatsApp numbers..."
twilio phone-numbers:list --properties "sid,phoneNumber,friendlyName" --no-limit | grep -i whatsapp || echo "No WhatsApp numbers found with 'whatsapp' in name"
echo ""

# Check messaging services
echo "================================================================================"
echo "✉️  MESSAGING SERVICES"
echo "================================================================================"
twilio api:messaging:v1:services:list
echo ""

# Check content templates (for interactive buttons)
echo "================================================================================"
echo "📋 CONTENT TEMPLATES (For Interactive Buttons)"
echo "================================================================================"
twilio api:content:v1:contents:list
echo ""

echo "================================================================================"
echo "✅ AUDIT COMPLETE"
echo "================================================================================"
echo ""
echo "Next steps:"
echo "1. Review the phone numbers above"
echo "2. Identify which numbers to use for Syria, Armenia, Guinea-Bissau"
echo "3. Check if webhook URLs are configured"
echo "4. Verify Content Template SIDs match Firebase configuration"
