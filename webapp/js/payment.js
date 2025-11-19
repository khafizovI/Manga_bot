import { getUser, setActiveSubscription, updateUserAvatar } from './auth.js';

updateUserAvatar();

let currentStep = 1; // 1: payment, 2: upload receipt
let receiptFile = null;
let receiptPreview = null;

function renderPayment() {
  const user = getUser();
  const container = document.getElementById('paymentContainer');

  if (!user) {
    container.innerHTML = `
      <p>Please log in to purchase a subscription.</p>
      <button onclick="window.location.href='profile.html'" class="auth-btn">Go to Profile</button>
    `;
    return;
  }

  if (currentStep === 1) {
    container.innerHTML = `
      <h1>Subscribe to MangaHub</h1>
      <p class="subtitle">Get unlimited access to all manga</p>

      <div class="payment-step">
        <div class="pricing-card">
          <h2>Monthly Subscription</h2>
          <div class="price">$9.99<span>/month</span></div>
          <ul class="features">
            <li>✓ Unlimited manga reading</li>
            <li>✓ Ad-free experience</li>
            <li>✓ Early access to new chapters</li>
            <li>✓ HD quality images</li>
          </ul>
        </div>

        <div class="payment-methods">
          <h3>Payment Method</h3>
          <div class="method-options">
            <label class="method-option">
              <input type="radio" name="payment" value="card" checked />
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <rect x="1" y="4" width="22" height="16" rx="2" ry="2"></rect>
                <line x1="1" y1="10" x2="23" y2="10"></line>
              </svg>
              <span>Credit/Debit Card</span>
            </label>
            <label class="method-option">
              <input type="radio" name="payment" value="other" />
              <span>Other Payment Method</span>
            </label>
          </div>

          <div class="card-form" id="cardForm">
            <input type="text" placeholder="Card Number" />
            <div class="card-row">
              <input type="text" placeholder="MM/YY" />
              <input type="text" placeholder="CVV" />
            </div>
            <input type="text" placeholder="Cardholder Name" />
          </div>

          <button class="pay-btn" id="proceedBtn">Proceed to Payment</button>
        </div>
      </div>
    `;

    // Payment method toggle
    document.querySelectorAll('input[name="payment"]').forEach(radio => {
      radio.addEventListener('change', (e) => {
        const cardForm = document.getElementById('cardForm');
        if (e.target.value === 'card') {
          cardForm.style.display = 'flex';
        } else {
          cardForm.style.display = 'none';
        }
      });
    });

    document.getElementById('proceedBtn').onclick = () => {
      alert('Payment processed! Please upload your receipt for verification.');
      currentStep = 2;
      renderPayment();
    };
  } else if (currentStep === 2) {
    container.innerHTML = `
      <h1>Subscribe to MangaHub</h1>
      <p class="subtitle">Get unlimited access to all manga</p>

      <div class="receipt-step">
        <h2>Upload Payment Receipt</h2>
        <p class="receipt-info">
          Please upload a screenshot or photo of your payment receipt for verification.
        </p>

        <div class="upload-area" id="uploadArea">
          ${receiptPreview ? `
            <div class="receipt-preview">
              <img src="${receiptPreview}" alt="Receipt preview" />
              <button class="change-file-btn" id="changeFileBtn">Change File</button>
            </div>
          ` : `
            <label class="upload-label" id="uploadLabel">
              <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                <polyline points="17 8 12 3 7 8"></polyline>
                <line x1="12" y1="3" x2="12" y2="15"></line>
              </svg>
              <p>Click to upload receipt</p>
              <p class="upload-hint">PNG, JPG up to 10MB</p>
              <input type="file" accept="image/*" id="fileInput" style="display: none;" />
            </label>
          `}
        </div>

        <button class="upload-btn" id="uploadBtn" ${!receiptFile ? 'disabled' : ''}>
          <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
            <polyline points="17 8 12 3 7 8"></polyline>
            <line x1="12" y1="3" x2="12" y2="15"></line>
          </svg>
          Upload Receipt
        </button>
      </div>
    `;

    setupFileUpload();
  }
}

function setupFileUpload() {
  const fileInput = document.getElementById('fileInput');
  const uploadLabel = document.getElementById('uploadLabel');
  const changeFileBtn = document.getElementById('changeFileBtn');
  const uploadBtn = document.getElementById('uploadBtn');

  if (fileInput) {
    fileInput.addEventListener('change', (e) => {
      const file = e.target.files[0];
      if (file) {
        receiptFile = file;
        const reader = new FileReader();
        reader.onloadend = () => {
          receiptPreview = reader.result;
          renderPayment();
        };
        reader.readAsDataURL(file);
      }
    });
  }

  if (uploadLabel) {
    uploadLabel.addEventListener('click', () => {
      fileInput.click();
    });
  }

  if (changeFileBtn) {
    changeFileBtn.onclick = () => {
      receiptFile = null;
      receiptPreview = null;
      renderPayment();
    };
  }

  if (uploadBtn) {
    uploadBtn.onclick = () => {
      if (receiptFile) {
        const user = getUser();
        const receipts = JSON.parse(localStorage.getItem('manga_receipts') || '[]');
        const newReceipt = {
          id: Date.now(),
          userId: user.email || 'guest',
          userName: user.name || 'Guest',
          file: receiptPreview,
          fileName: receiptFile.name,
          uploadedAt: new Date().toISOString(),
          status: 'pending'
        };
        receipts.push(newReceipt);
        localStorage.setItem('manga_receipts', JSON.stringify(receipts));

        // Auto-activate subscription (in real app, admin would verify first)
        const expiresAt = new Date();
        expiresAt.setDate(expiresAt.getDate() + 30);
        setActiveSubscription({
          plan: 'Monthly',
          expiresAt: expiresAt.toISOString(),
          activatedAt: new Date().toISOString()
        });

        container.innerHTML = `
          <div class="success-message">
            <svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="var(--secondary)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path>
              <polyline points="22 4 12 14.01 9 11.01"></polyline>
            </svg>
            <h2>Receipt Uploaded Successfully!</h2>
            <p>Your subscription will be activated after admin verification.</p>
          </div>
        `;

        setTimeout(() => {
          window.location.href = 'profile.html';
        }, 2000);
      }
    };
  }
}

const container = document.getElementById('paymentContainer');
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', renderPayment);
} else {
  renderPayment();
}

