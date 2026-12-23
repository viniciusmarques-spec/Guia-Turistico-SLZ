// Guia SLZ — Utilitários front-end (CSRF helper + cálculo de reservas)
document.addEventListener("DOMContentLoaded", () => {
  // Auto-fechar alertas de sucesso/info após 6s
  document.querySelectorAll(".alert.auto-dismiss").forEach((el) => {
    setTimeout(() => {
      try {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(el);
        bsAlert.close();
      } catch (_e) {}
    }, 6000);
  });

  // Atualização dinâmica do valor total na reserva (V5)
  const participantsInput = document.getElementById("participants-input");
  const totalDisplay = document.getElementById("reservation-total-display");
  if (participantsInput && totalDisplay) {
    const unitPrice = parseFloat(totalDisplay.dataset.unitPrice || "0");
    const updateTotal = () => {
      const qty = Math.max(1, parseInt(participantsInput.value || "1", 10));
      const total = (unitPrice * qty).toFixed(2).replace(".", ",");
      totalDisplay.textContent = `R$ ${total}`;
    };
    participantsInput.addEventListener("input", updateTotal);
    updateTotal();
  }
});

function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute("content") : "";
}
