# 🧾 Automated Billing System

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090979,50:301b70,100:00d4ff&height=220&section=header&text=Automated%20Billing%20System&fontSize=38&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=A%20Smart%2C%20Simple%20%26%20Efficient%20Desktop%20Billing%20Solution&descAlignY=60&descSize=15" width="100%" />

### A Smart, Simple & Efficient Desktop Billing Solution

Automate billing operations, manage business records, and generate professional invoices with ease.

<br>

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=18&duration=2500&pause=800&color=00D4FF&center=true&vCenter=true&width=650&lines=Smart+Billing+Management;Automated+GST+Calculations;Professional+PDF+Invoices;Simple+and+Efficient+Desktop+Application" alt="Animated typing introduction" />

<br>

<img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white" />
<img src="https://img.shields.io/badge/GUI-Tkinter-orange" />
<img src="https://img.shields.io/badge/Database-SQLite-blue?logo=sqlite&logoColor=white" />
<img src="https://img.shields.io/badge/PDF-ReportLab-red" />
<img src="https://img.shields.io/badge/Project-Desktop%20Application-success" />

<br><br>

[Overview](#-overview) • [Features](#-key-features) • [Technology](#-technology-stack) • [Installation](#️-installation--setup)

</div>

---

## 📌 Overview

**Automated Billing System** is a Python-based desktop application developed to simplify and automate everyday billing operations.

Designed with a user-friendly graphical interface using **Tkinter**, the application provides an organized way to manage products, maintain customer information, generate bills, calculate GST, and create professional PDF invoices.

It uses **SQLite** for reliable local data storage and **ReportLab** for invoice generation, bringing essential billing operations together in one application.

> 💡 **The goal:** Make billing faster, reduce manual calculation errors, and organize business transactions efficiently.

---

## 🖥️ Application Highlights

<!-- Add your actual application screenshots in the screenshots folder -->

<div align="center">

<img src="screenshots/dashboard.png" width="85%" alt="Application Dashboard"/>

**Application Dashboard**

<br><br>

<img src="screenshots/billing.png" width="85%" alt="Billing Interface"/>

**Billing Interface**

<br><br>

<img src="screenshots/invoice.png" width="85%" alt="Generated Invoice"/>

**Generated PDF Invoice**

</div>

---

## ✨ Key Features

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=gradient&customColorList=6,12,20&height=3&section=header" width="80%" />

</div>

### 📊 1. Dashboard

- Centralized application interface.
- Convenient navigation between billing modules.
- Organized access to essential operations.

### 📦 2. Product Management

- Maintain product information.
- Store product names and prices.
- Manage available stock quantities.
- Configure product-wise GST rates.

### 👥 3. Customer Management

- Maintain customer records.
- Store customer names and contact details.
- Manage email addresses and billing addresses.
- Retrieve customer information for billing.

### 🧮 4. Automated Billing

- Generate bills using selected products.
- Enter product quantities.
- Calculate item totals automatically.
- Apply discounts.
- Calculate the final payable amount.

### 💰 5. GST Calculation

- Support GST-based billing.
- Calculate applicable tax amounts.
- Separate CGST and SGST components where applicable.
- Include tax calculations in the final invoice.

### 📄 6. PDF Invoice Generation

- Generate professional PDF invoices.
- Include customer and product information.
- Display item quantities, prices, and GST details.
- Show subtotal, discount, tax, and grand total.

### 📚 7. Billing Records

- Store billing transaction details.
- Maintain invoice information.
- Preserve individual bill items.
- Support access to previous billing records.

---

## 🛠️ Technology Stack

<div align="center">

<img src="https://skillicons.dev/icons?i=python,sqlite&theme=dark" alt="Technology icons" />

<br><br>

</div>

| Technology | Application |
| ---------- | ----------- |
| Python | Core application development |
| Tkinter | Desktop graphical interface |
| SQLite | Local database management |
| SQL | Database queries and operations |
| ReportLab | PDF invoice generation |

---

## 🏗️ Project Architecture

```text
Automated-Billing-System/
│
├── assets/
│   └── logo.png
│
├── database/
│   └── billing.db
│
├── invoices/
│
├── screenshots/
│   ├── dashboard.png
│   ├── billing.png
│   └── invoice.png
│
├── src/
│   ├── main.py
│   ├── database.py
│   ├── dashboard.py
│   ├── products.py
│   ├── customers.py
│   ├── billing.py
│   └── invoice.py
│
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## 🗄️ Database Design

The application uses SQLite to store and manage billing information.

### Database Tables

| Table | Description |
| ----- | ----------- |
| `products` | Stores product names, prices, stock, and GST rates. |
| `customers` | Stores customer details and contact information. |
| `bills` | Stores invoice numbers, dates, discounts, taxes, and totals. |
| `bill_items` | Stores individual products and quantities associated with each bill. |

### Billing Calculation

The system uses the following general calculation:

**Item Total**

`Quantity × Unit Price`

**Subtotal**

`Sum of all item totals`

**Taxable Amount**

`Subtotal − Discount`

**Grand Total**

`Taxable Amount + GST`

CGST and SGST are calculated according to the applicable GST rate and billing configuration.

---

## ⚙️ Installation & Setup

Follow these steps to run the application on your computer.

### Step 1: Clone the Repository

```bash
git clone https://github.com/soham-patra19/Automated-Billing-System.git
```

### Step 2: Open the Project Directory

```bash
cd Automated-Billing-System
```

### Step 3: Install Required Dependencies

```bash
pip install -r requirements.txt
```

If ReportLab is not included in your requirements file:

```bash
pip install reportlab
```

**Note:** Tkinter and SQLite are included with many Python installations. Linux users may need to install Tkinter separately.

### Step 4: Run the Application

```bash
python src/main.py
```

The desktop application should now launch.

---

## 🔄 Application Workflow

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:090979,100:00d4ff&height=3&section=header" width="80%" />

</div>

```mermaid
flowchart TD
    A([START]) --> B[Open Application]
    B --> C[Dashboard]
    C --> D[Products]
    C --> E[Customers]
    D --> F[Create New Bill]
    E --> F
    F --> G[Select Products]
    G --> H[Enter Quantities]
    H --> I[Calculate Subtotal]
    I --> J[Apply Discount & GST]
    J --> K[Calculate Total]
    K --> L[Generate PDF Invoice]
    L --> M[Save Billing Records]
    M --> N([END])

    style A fill:#123c69,color:#fff
    style N fill:#123c69,color:#fff
    style F fill:#302b63,color:#fff
    style L fill:#006b8f,color:#fff
```

---

## 🎯 Project Objectives

- Automate traditional billing operations.
- Minimize manual calculation errors.
- Simplify product and customer management.
- Generate accurate GST-based invoices.
- Maintain organized transaction records.
- Improve the efficiency of billing operations.

---

## 🚀 Future Enhancements

The following features can be considered for future versions:

- 🔐 Secure login and user authentication.
- 📈 Advanced sales analytics and visual reports.
- 📦 Automated inventory and stock alerts.
- 💳 Digital payment integration.
- ☁️ Cloud-based database synchronization.
- 📧 Email invoice delivery.
- 🎨 Improved dashboard customization.

---

## 📚 What I Learned

Developing this project helped me gain practical experience in:

- Python programming and modular application development.
- Desktop GUI development using Tkinter.
- SQLite database design and integration.
- SQL queries and data management.
- Automated billing and GST calculations.
- PDF generation using ReportLab.
- Connecting multiple modules into a complete application.

---

## 👨‍💻 Developer

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:141e30,100:243b55&height=90&section=header&text=Soham%20Patra&fontSize=30&fontColor=ffffff" width="80%" />

**Soham Patra**

GitHub: [@soham-patra19](https://github.com/soham-patra19)

[![GitHub](https://img.shields.io/badge/GitHub-Profile-181717?style=for-the-badge&logo=github)](https://github.com/soham-patra19)

</div>

---

## ⭐ Show Your Support

If you find this project useful or interesting, consider giving it a ⭐ on GitHub.

Feedback, suggestions, and contributions are always welcome!

<div align="center">

<a href="https://github.com/soham-patra19/Automated-Billing-System">
<img src="https://img.shields.io/badge/⭐%20Star%20This%20Project-GitHub-blueviolet?style=for-the-badge" />
</a>

<br><br>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090979,50:301b70,100:00d4ff&height=150&section=footer&text=Built%20with%20Python&fontSize=25&fontColor=ffffff&animation=fadeIn&fontAlignY=65" width="100%" />

**💻 Built with Python | Designed for Smarter Billing**

*Turning manual billing into a simpler, faster, and more organized experience.*

</div>

