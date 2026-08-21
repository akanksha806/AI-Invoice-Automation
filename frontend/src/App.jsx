import { useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const [invoices, setInvoices] = useState([]);
  const [customers, setCustomers] = useState([]);
  const [prompt, setPrompt] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [createdInvoice, setCreatedInvoice] = useState(null);

  const loadData = async () => {
    try {
      const [invoiceRes, customerRes] = await Promise.all([
        fetch(`${API}/invoices/`),
        fetch(`${API}/customers/`),
      ]);

      if (invoiceRes.ok) {
        setInvoices(await invoiceRes.json());
      }

      if (customerRes.ok) {
        setCustomers(await customerRes.json());
      }
    } catch (error) {
      console.error("Failed to load data:", error);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const createInvoice = async () => {
    if (!prompt.trim()) {
      setMessage("Please describe the invoice first.");
      return;
    }

    setLoading(true);
    setMessage("");
    setCreatedInvoice(null);

    try {
      const response = await fetch(`${API}/ai/create-invoice`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          text: prompt,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data?.detail?.message ||
            data?.detail ||
            "Invoice creation failed"
        );
      }

      setCreatedInvoice(data);
      setMessage("Invoice created successfully 🎉");
      setPrompt("");
      await loadData();
    } catch (error) {
      setMessage(error.message);
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = async (invoiceId) => {
    try {
      const response = await fetch(`${API}/invoices/${invoiceId}/pdf`);

      if (!response.ok) {
        throw new Error("Unable to download PDF");
      }

      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = url;
      link.download = `invoice-${invoiceId}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();

      window.URL.revokeObjectURL(url);
    } catch (error) {
      setMessage(error.message);
    }
  };

  const totalRevenue = invoices.reduce(
    (sum, invoice) => sum + Number(invoice.total || 0),
    0
  );

  const pendingInvoices = invoices.filter(
    (invoice) => invoice.payment_status === "Pending"
  ).length;

  return (
    <div className="app">
      {/* SIDEBAR */}
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">✦</div>
          <div>
            <h2>InvoiceAI</h2>
            <span>Smart invoicing</span>
          </div>
        </div>

        <nav>
          <button
            className={activeTab === "dashboard" ? "nav-item active" : "nav-item"}
            onClick={() => setActiveTab("dashboard")}
          >
            <span>⌂</span>
            Dashboard
          </button>

          <button
            className={activeTab === "create" ? "nav-item active" : "nav-item"}
            onClick={() => setActiveTab("create")}
          >
            <span>✦</span>
            AI Create Invoice
          </button>

          <button
            className={activeTab === "invoices" ? "nav-item active" : "nav-item"}
            onClick={() => setActiveTab("invoices")}
          >
            <span>▤</span>
            Invoices
          </button>

          <button
            className={activeTab === "customers" ? "nav-item active" : "nav-item"}
            onClick={() => setActiveTab("customers")}
          >
            <span>♙</span>
            Customers
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="ai-card">
            <div className="ai-spark">✦</div>
            <strong>AI Powered</strong>
            <p>Create invoices using natural language.</p>
          </div>
        </div>
      </aside>

      {/* MAIN */}
      <main className="main">
        <header className="topbar">
          <div>
            <p className="eyebrow">AI INVOICE AUTOMATION</p>
            <h1>
              {activeTab === "dashboard" && "Good morning 👋"}
              {activeTab === "create" && "Create an invoice"}
              {activeTab === "invoices" && "Invoices"}
              {activeTab === "customers" && "Customers"}
            </h1>
          </div>

          <button
            className="primary-btn"
            onClick={() => setActiveTab("create")}
          >
            + New Invoice
          </button>
        </header>

        {message && (
          <div
            className={
              message.includes("successfully")
                ? "alert success"
                : "alert error"
            }
          >
            {message}
          </div>
        )}

        {/* DASHBOARD */}
        {activeTab === "dashboard" && (
          <section>
            <div className="stats">
              <div className="stat-card">
                <div className="stat-top">
                  <span>Total Invoices</span>
                  <div className="stat-icon purple">▤</div>
                </div>
                <strong>{invoices.length}</strong>
                <small>Invoices created</small>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span>Total Revenue</span>
                  <div className="stat-icon green">₹</div>
                </div>
                <strong>₹{totalRevenue.toLocaleString("en-IN")}</strong>
                <small>Invoice value</small>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span>Pending</span>
                  <div className="stat-icon orange">◷</div>
                </div>
                <strong>{pendingInvoices}</strong>
                <small>Payment pending</small>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span>Customers</span>
                  <div className="stat-icon blue">♙</div>
                </div>
                <strong>{customers.length}</strong>
                <small>Registered customers</small>
              </div>
            </div>

            <div className="content-grid">
              <div className="panel ai-panel">
                <div className="panel-heading">
                  <div>
                    <p className="eyebrow">AI ASSISTANT</p>
                    <h2>Create invoice with AI</h2>
                  </div>
                  <div className="large-spark">✦</div>
                </div>

                <p className="muted">
                  Simply describe what you need. AI will extract the customer,
                  product, quantity, price, tax and due date.
                </p>

                <textarea
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  placeholder="Example: Create an invoice for Rahul Sharma for 3 laptops at ₹50,000 each with 18% tax and due date 2026-09-10"
                />

                <div className="example-row">
                  <button
                    onClick={() =>
                      setPrompt(
                        "Create an invoice for Test Customer for 2 laptops at 50000 each, with 18% tax and due date 2026-09-03"
                      )
                    }
                  >
                    Use example
                  </button>
                </div>

                <button
                  className="primary-btn wide"
                  onClick={createInvoice}
                  disabled={loading}
                >
                  {loading ? "Creating invoice..." : "✦ Generate Invoice"}
                </button>
              </div>

              <div className="panel">
                <div className="panel-heading">
                  <div>
                    <p className="eyebrow">RECENT</p>
                    <h2>Recent invoices</h2>
                  </div>
                  <button
                    className="text-btn"
                    onClick={() => setActiveTab("invoices")}
                  >
                    View all →
                  </button>
                </div>

                {invoices.length === 0 ? (
                  <div className="empty">
                    <div>▤</div>
                    <p>No invoices yet</p>
                  </div>
                ) : (
                  <div className="invoice-list">
                    {invoices.slice(-5).reverse().map((invoice) => (
                      <InvoiceRow
                        key={invoice.id}
                        invoice={invoice}
                        onDownload={downloadPDF}
                      />
                    ))}
                  </div>
                )}
              </div>
            </div>

            {createdInvoice && (
              <InvoiceResult
                invoice={createdInvoice}
                onDownload={downloadPDF}
              />
            )}
          </section>
        )}

        {/* CREATE */}
        {activeTab === "create" && (
          <section className="create-layout">
            <div className="panel create-panel">
              <div className="panel-heading">
                <div>
                  <p className="eyebrow">NATURAL LANGUAGE</p>
                  <h2>Tell AI what invoice you need</h2>
                </div>
                <div className="large-spark">✦</div>
              </div>

              <p className="muted">
                You don't need to fill every field manually. Just describe the
                invoice in normal language.
              </p>

              <label>Invoice description</label>

              <textarea
                className="big-textarea"
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Create an invoice for Test Customer for 2 laptops at 50000 each, with 18% tax and due date 2026-09-03"
              />

              <div className="suggestions">
                <span>Try:</span>
                <button
                  onClick={() =>
                    setPrompt(
                      "Create an invoice for Test Customer for 2 laptops at 50000 each, with 18% tax and due date 2026-09-03"
                    )
                  }
                >
                  Laptop invoice
                </button>
                <button
                  onClick={() =>
                    setPrompt(
                      "Create an invoice for Test Customer for 5 monitors at 15000 each, with 18% tax and due date 2026-09-15"
                    )
                  }
                >
                  Monitor invoice
                </button>
              </div>

              <button
                className="primary-btn wide"
                onClick={createInvoice}
                disabled={loading}
              >
                {loading ? "AI is creating..." : "✦ Create Invoice"}
              </button>
            </div>

            <div className="panel how-panel">
              <p className="eyebrow">HOW IT WORKS</p>
              <h2>From words to invoice</h2>

              <div className="steps">
                <Step number="01" title="Describe" text="Write your invoice request naturally." />
                <Step number="02" title="AI extracts" text="AI identifies customer, product, price, tax and date." />
                <Step number="03" title="Database" text="Invoice information is stored in the database." />
                <Step number="04" title="PDF" text="A professional PDF invoice is generated automatically." />
              </div>
            </div>

            {createdInvoice && (
              <InvoiceResult
                invoice={createdInvoice}
                onDownload={downloadPDF}
              />
            )}
          </section>
        )}

        {/* INVOICES */}
        {activeTab === "invoices" && (
          <section className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">DATABASE</p>
                <h2>All invoices</h2>
              </div>
              <button className="secondary-btn" onClick={loadData}>
                ↻ Refresh
              </button>
            </div>

            {invoices.length === 0 ? (
              <div className="empty">
                <div>▤</div>
                <p>No invoices found.</p>
              </div>
            ) : (
              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Invoice</th>
                      <th>Date</th>
                      <th>Customer ID</th>
                      <th>Total</th>
                      <th>Status</th>
                      <th>PDF</th>
                    </tr>
                  </thead>

                  <tbody>
                    {invoices
                      .slice()
                      .reverse()
                      .map((invoice) => (
                        <tr key={invoice.id}>
                          <td>
                            <strong>{invoice.invoice_number}</strong>
                          </td>
                          <td>{invoice.invoice_date}</td>
                          <td>#{invoice.customer_id}</td>
                          <td>
                            <strong>
                              ₹{Number(invoice.total).toLocaleString("en-IN")}
                            </strong>
                          </td>
                          <td>
                            <span className="status pending">
                              {invoice.payment_status}
                            </span>
                          </td>
                          <td>
                            <button
                              className="download-btn"
                              onClick={() => downloadPDF(invoice.id)}
                            >
                              ↓ PDF
                            </button>
                          </td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {/* CUSTOMERS */}
        {activeTab === "customers" && (
          <section className="panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">DATABASE</p>
                <h2>Customers</h2>
              </div>
              <button className="secondary-btn" onClick={loadData}>
                ↻ Refresh
              </button>
            </div>

            {customers.length === 0 ? (
              <div className="empty">
                <div>♙</div>
                <p>No customers found.</p>
              </div>
            ) : (
              <div className="customer-grid">
                {customers.map((customer) => (
                  <div className="customer-card" key={customer.id}>
                    <div className="avatar">
                      {customer.name?.charAt(0)?.toUpperCase() || "C"}
                    </div>

                    <div>
                      <h3>{customer.name}</h3>
                      <p>{customer.email}</p>
                      <p>{customer.phone}</p>
                      <small>{customer.address}</small>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}
      </main>
    </div>
  );
}

function InvoiceRow({ invoice, onDownload }) {
  return (
    <div className="invoice-row">
      <div className="invoice-icon">₹</div>

      <div className="invoice-info">
        <strong>{invoice.invoice_number}</strong>
        <span>Customer #{invoice.customer_id}</span>
      </div>

      <div className="invoice-amount">
        <strong>₹{Number(invoice.total).toLocaleString("en-IN")}</strong>
        <span>{invoice.payment_status}</span>
      </div>

      <button
        className="download-btn"
        onClick={() => onDownload(invoice.id)}
      >
        PDF
      </button>
    </div>
  );
}

function InvoiceResult({ invoice, onDownload }) {
  return (
    <div className="result-card">
      <div className="result-icon">✓</div>

      <div className="result-content">
        <p className="eyebrow">SUCCESS</p>
        <h2>Invoice {invoice.invoice_number} created</h2>

        <div className="result-grid">
          <div>
            <span>Product</span>
            <strong>{invoice.product_name}</strong>
          </div>

          <div>
            <span>Quantity</span>
            <strong>{invoice.quantity}</strong>
          </div>

          <div>
            <span>Subtotal</span>
            <strong>₹{Number(invoice.subtotal).toLocaleString("en-IN")}</strong>
          </div>

          <div>
            <span>Tax</span>
            <strong>₹{Number(invoice.tax).toLocaleString("en-IN")}</strong>
          </div>

          <div>
            <span>Total</span>
            <strong>₹{Number(invoice.total).toLocaleString("en-IN")}</strong>
          </div>

          <div>
            <span>Due date</span>
            <strong>{invoice.due_date}</strong>
          </div>
        </div>

        <button
          className="primary-btn"
          onClick={() => onDownload(invoice.invoice_id)}
        >
          ↓ Download PDF
        </button>
      </div>
    </div>
  );
}

function Step({ number, title, text }) {
  return (
    <div className="step">
      <div className="step-number">{number}</div>

      <div>
        <strong>{title}</strong>
        <p>{text}</p>
      </div>
    </div>
  );
}

export default App;