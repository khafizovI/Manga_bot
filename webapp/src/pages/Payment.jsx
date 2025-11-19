import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { CreditCard, Upload, CheckCircle } from 'lucide-react'
import { useAuth } from '../context/AuthContext.jsx'
import './Payment.css'

const Payment = () => {
  const { user, setActiveSubscription } = useAuth()
  const navigate = useNavigate()
  const [step, setStep] = useState(1) // 1: payment, 2: upload receipt
  const [paymentMethod, setPaymentMethod] = useState('card')
  const [receiptFile, setReceiptFile] = useState(null)
  const [receiptPreview, setReceiptPreview] = useState(null)
  const [uploaded, setUploaded] = useState(false)

  const handlePayment = () => {
    if (paymentMethod === 'card') {
      // Simulate payment processing
      alert('Payment processed! Please upload your receipt for verification.')
      setStep(2)
    } else {
      setStep(2)
    }
  }

  const handleFileChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      setReceiptFile(file)
      const reader = new FileReader()
      reader.onloadend = () => {
        setReceiptPreview(reader.result)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleUploadReceipt = () => {
    if (receiptFile) {
      // Save receipt to localStorage (in real app, this would go to a server)
      const receipts = JSON.parse(localStorage.getItem('manga_receipts') || '[]')
      const newReceipt = {
        id: Date.now(),
        userId: user?.email || 'guest',
        userName: user?.name || 'Guest',
        file: receiptPreview,
        fileName: receiptFile.name,
        uploadedAt: new Date().toISOString(),
        status: 'pending'
      }
      receipts.push(newReceipt)
      localStorage.setItem('manga_receipts', JSON.stringify(receipts))

      setUploaded(true)
      
      // Auto-activate subscription after upload (in real app, admin would verify first)
      setTimeout(() => {
        const expiresAt = new Date()
        expiresAt.setDate(expiresAt.getDate() + 30) // 30 days subscription
        setActiveSubscription({
          plan: 'Monthly',
          expiresAt: expiresAt.toISOString(),
          activatedAt: new Date().toISOString()
        })
        alert('Receipt uploaded! Your subscription will be activated after admin verification.')
        navigate('/profile')
      }, 2000)
    }
  }

  if (!user) {
    return (
      <div className="payment-page">
        <div className="payment-container">
          <p>Please log in to purchase a subscription.</p>
          <button onClick={() => navigate('/profile')} className="auth-btn">
            Go to Profile
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="payment-page">
      <div className="payment-container">
        <h1>Subscribe to MangaHub</h1>
        <p className="subtitle">Get unlimited access to all manga</p>

        {step === 1 && (
          <div className="payment-step">
            <div className="pricing-card">
              <h2>Monthly Subscription</h2>
              <div className="price">$9.99<span>/month</span></div>
              <ul className="features">
                <li>✓ Unlimited manga reading</li>
                <li>✓ Ad-free experience</li>
                <li>✓ Early access to new chapters</li>
                <li>✓ HD quality images</li>
              </ul>
            </div>

            <div className="payment-methods">
              <h3>Payment Method</h3>
              <div className="method-options">
                <label className="method-option">
                  <input
                    type="radio"
                    name="payment"
                    value="card"
                    checked={paymentMethod === 'card'}
                    onChange={(e) => setPaymentMethod(e.target.value)}
                  />
                  <CreditCard size={24} />
                  <span>Credit/Debit Card</span>
                </label>
                <label className="method-option">
                  <input
                    type="radio"
                    name="payment"
                    value="other"
                    checked={paymentMethod === 'other'}
                    onChange={(e) => setPaymentMethod(e.target.value)}
                  />
                  <span>Other Payment Method</span>
                </label>
              </div>

              {paymentMethod === 'card' && (
                <div className="card-form">
                  <input type="text" placeholder="Card Number" />
                  <div className="card-row">
                    <input type="text" placeholder="MM/YY" />
                    <input type="text" placeholder="CVV" />
                  </div>
                  <input type="text" placeholder="Cardholder Name" />
                </div>
              )}

              <button className="pay-btn" onClick={handlePayment}>
                Proceed to Payment
              </button>
            </div>
          </div>
        )}

        {step === 2 && !uploaded && (
          <div className="receipt-step">
            <h2>Upload Payment Receipt</h2>
            <p className="receipt-info">
              Please upload a screenshot or photo of your payment receipt for verification.
            </p>

            <div className="upload-area">
              {receiptPreview ? (
                <div className="receipt-preview">
                  <img src={receiptPreview} alt="Receipt preview" />
                  <button
                    className="change-file-btn"
                    onClick={() => {
                      setReceiptFile(null)
                      setReceiptPreview(null)
                    }}
                  >
                    Change File
                  </button>
                </div>
              ) : (
                <label className="upload-label">
                  <Upload size={48} />
                  <p>Click to upload receipt</p>
                  <p className="upload-hint">PNG, JPG up to 10MB</p>
                  <input
                    type="file"
                    accept="image/*"
                    onChange={handleFileChange}
                    style={{ display: 'none' }}
                  />
                </label>
              )}
            </div>

            <button
              className="upload-btn"
              onClick={handleUploadReceipt}
              disabled={!receiptFile}
            >
              <Upload size={20} />
              Upload Receipt
            </button>
          </div>
        )}

        {uploaded && (
          <div className="success-message">
            <CheckCircle size={64} />
            <h2>Receipt Uploaded Successfully!</h2>
            <p>Your subscription will be activated after admin verification.</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Payment

