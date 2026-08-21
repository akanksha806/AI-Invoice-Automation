# 🤖 AI Invoice Automation

An AI-powered invoice automation system that allows users to create professional invoices using natural language.

Instead of manually filling customer details, products, quantity, price, tax and due date, users can simply describe the invoice in a normal sentence. The system processes the request, stores the invoice in the database and automatically generates a downloadable PDF invoice.

---

## ✨ Features

- 🤖 AI-powered natural language invoice creation
- 👤 Customer management
- 🧾 Automatic invoice generation
- 💰 Automatic subtotal, tax and total calculation
- 📅 Due date handling
- 🗄️ Database storage using SQLAlchemy
- 📄 Professional PDF invoice generation
- 📥 Download generated invoices as PDF
- 📊 Dashboard with invoice statistics
- 📋 Invoice history
- 🔎 Customer and invoice data retrieval
- ⚡ FastAPI backend
- ⚛️ React frontend
- 🎨 Modern dark-themed UI

---

## 🏗️ How It Works

```text
User
  ↓
Natural Language Invoice Request
  ↓
AI Processing
  ↓
Customer & Invoice Data Extraction
  ↓
Database
  ↓
Invoice Calculation
  ↓
PDF Generation
  ↓
Download Invoice
