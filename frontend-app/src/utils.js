export function formatCurrency(value) {
  const numericValue = Number(value || 0);
  return `${numericValue.toLocaleString("fa-IR")} ریال`;
}

export function formatNumber(value) {
  if (value === null || value === undefined || value === "") {
    return "-";
  }

  return Number(value).toLocaleString("fa-IR");
}

export function formatDateTime(value) {
  if (!value) {
    return "-";
  }

  return new Date(value).toLocaleString("fa-IR");
}

export function formatDate(value) {
  if (!value) {
    return "-";
  }

  return new Date(value).toLocaleDateString("fa-IR");
}

export function getErrorMessage(error, fallback) {
  return (
    error?.response?.data?.detail ||
    error?.response?.data?.message ||
    fallback
  );
}

export function buildPatientPayload(form) {
  return {
    first_name: form.first_name.trim(),
    last_name: form.last_name.trim(),
    drug: Number(form.drug),
    phone: form.phone.trim() || null,
    phone2: form.phone2.trim() || null,
    national_code: form.national_code.trim(),
    file_number: form.file_number.trim(),
    last_visit: form.last_visit || null,
    dosage: form.dosage === "" ? null : form.dosage,
    active: form.active,
  };
}
