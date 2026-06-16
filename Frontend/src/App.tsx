import { FormEvent, useState } from 'react'

type PatientFormState = {
  first_name: string
  last_name: string
  date_of_birth: string
  gender: string
  phone: string
  email: string
  address_line1: string
  address_line2: string
  city: string
  state: string
  postal_code: string
  country: string
  emergency_contact_name: string
  emergency_contact_phone: string
  national_id: string
  insurance_policy_number: string
  notes: string
}

type ApiResult = {
  status: number
  correlationId: string | null
  payload: unknown
}

const initialState: PatientFormState = {
  first_name: 'Asha',
  last_name: 'Kumar',
  date_of_birth: '1995-02-14',
  gender: 'Female',
  phone: '555-0101',
  email: 'asha@example.com',
  address_line1: '42 Health St',
  address_line2: 'Suite 3',
  city: 'Hyderabad',
  state: 'Telangana',
  postal_code: '500001',
  country: 'India',
  emergency_contact_name: 'Ravi Kumar',
  emergency_contact_phone: '555-0202',
  national_id: 'IND123456789',
  insurance_policy_number: 'POL123456',
  notes: 'Needs language support',
}

function App() {
  const [apiBaseUrl, setApiBaseUrl] = useState('http://localhost:8000')
  const [bearerToken, setBearerToken] = useState('')
  const [correlationId, setCorrelationId] = useState<string>(crypto.randomUUID())
  const [patientId, setPatientId] = useState('')
  const [version, setVersion] = useState(1)
  const [formState, setFormState] = useState<PatientFormState>(initialState)
  const [result, setResult] = useState<ApiResult | null>(null)
  const [loading, setLoading] = useState(false)

  async function callApi(path: string, method: 'GET' | 'POST' | 'PUT', body?: unknown) {
    setLoading(true)
    try {
      const response = await fetch(`${apiBaseUrl}${path}`, {
        method,
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${bearerToken}`,
          'X-Correlation-ID': correlationId,
        },
        body: body ? JSON.stringify(body) : undefined,
      })

      const payload = await response.json()
      const resolvedCorrelationId = response.headers.get('X-Correlation-ID')
      setResult({ status: response.status, correlationId: resolvedCorrelationId, payload })

      if (response.ok && typeof payload === 'object' && payload !== null) {
        if (method === 'POST' && 'patient_id' in payload) {
          setPatientId(String((payload as { patient_id: string }).patient_id))
        }
        if ((method === 'POST' || method === 'PUT') && 'version' in payload) {
          setVersion((payload as { version: number }).version)
        }
      }
    } finally {
      setLoading(false)
    }
  }

  function updateField<K extends keyof PatientFormState>(key: K, value: PatientFormState[K]) {
    setFormState((current) => ({ ...current, [key]: value }))
  }

  function buildCreatePayload() {
    return formState
  }

  function buildUpdatePayload() {
    return {
      version,
      first_name: formState.first_name,
      last_name: formState.last_name,
      gender: formState.gender,
      phone: formState.phone,
      email: formState.email || null,
      address_line1: formState.address_line1,
      address_line2: formState.address_line2 || null,
      city: formState.city,
      state: formState.state,
      postal_code: formState.postal_code,
      country: formState.country,
      emergency_contact_name: formState.emergency_contact_name || null,
      emergency_contact_phone: formState.emergency_contact_phone || null,
      insurance_policy_number: formState.insurance_policy_number || null,
      notes: formState.notes || null,
    }
  }

  function requirePatientId(action: 'update' | 'lookup') {
    if (patientId) {
      return true
    }

    setResult({
      status: 0,
      correlationId: null,
      payload: { error: `Patient ID is required for ${action}.` },
    })
    return false
  }

  function handleCreate(event: FormEvent) {
    event.preventDefault()
    void callApi('/api/v1/patients', 'POST', buildCreatePayload())
  }

  function handleUpdate() {
    if (!requirePatientId('update')) {
      return
    }
    void callApi(`/api/v1/patients/${patientId}`, 'PUT', buildUpdatePayload())
  }

  function handleLookup() {
    if (!requirePatientId('lookup')) {
      return
    }
    void callApi(`/api/v1/patients/${patientId}`, 'GET')
  }

  return (
    <main className="page-shell">
      <section className="hero-panel">
        <p className="eyebrow">HMS-1</p>
        <h1>Patient command deck</h1>
        <p className="hero-copy">
          Create, update, and retrieve patient records against the HMS patient-management API with
          contract-aligned headers, correlation IDs, and explicit bearer-token control.
        </p>
      </section>

      <section className="workspace-grid">
        <div className="panel">
          <h2>Connection</h2>
          <label>
            API base URL
            <input value={apiBaseUrl} onChange={(event) => setApiBaseUrl(event.target.value)} />
          </label>
          <label>
            Bearer token
            <textarea
              rows={4}
              value={bearerToken}
              onChange={(event) => setBearerToken(event.target.value)}
              placeholder="Paste a JWT with sub and role claims"
            />
          </label>
          <label>
            Correlation ID
            <div className="inline-row">
              <input value={correlationId} onChange={(event) => setCorrelationId(event.target.value)} />
              <button type="button" className="secondary-button" onClick={() => setCorrelationId(crypto.randomUUID())}>
                Refresh
              </button>
            </div>
          </label>
          <p className="hint-copy">
            Use backend test-style tokens for local validation. The UI does not mint tokens because
            authentication remains an external service concern in the approved design.
          </p>
        </div>

        <div className="panel wide-panel">
          <div className="panel-header">
            <div>
              <h2>Patient payload</h2>
              <p>Fields mirror the frozen create and update contract.</p>
            </div>
            <label className="patient-id-label">
              Patient ID
              <input value={patientId} onChange={(event) => setPatientId(event.target.value)} placeholder="PAT-..." />
            </label>
          </div>

          <form className="patient-form" onSubmit={handleCreate}>
            <div className="form-grid">
              <label><span>First name</span><input value={formState.first_name} onChange={(event) => updateField('first_name', event.target.value)} /></label>
              <label><span>Last name</span><input value={formState.last_name} onChange={(event) => updateField('last_name', event.target.value)} /></label>
              <label><span>Date of birth</span><input type="date" value={formState.date_of_birth} onChange={(event) => updateField('date_of_birth', event.target.value)} /></label>
              <label><span>Gender</span><input value={formState.gender} onChange={(event) => updateField('gender', event.target.value)} /></label>
              <label><span>Phone</span><input value={formState.phone} onChange={(event) => updateField('phone', event.target.value)} /></label>
              <label><span>Email</span><input value={formState.email} onChange={(event) => updateField('email', event.target.value)} /></label>
              <label><span>Address line 1</span><input value={formState.address_line1} onChange={(event) => updateField('address_line1', event.target.value)} /></label>
              <label><span>Address line 2</span><input value={formState.address_line2} onChange={(event) => updateField('address_line2', event.target.value)} /></label>
              <label><span>City</span><input value={formState.city} onChange={(event) => updateField('city', event.target.value)} /></label>
              <label><span>State</span><input value={formState.state} onChange={(event) => updateField('state', event.target.value)} /></label>
              <label><span>Postal code</span><input value={formState.postal_code} onChange={(event) => updateField('postal_code', event.target.value)} /></label>
              <label><span>Country</span><input value={formState.country} onChange={(event) => updateField('country', event.target.value)} /></label>
              <label><span>Emergency contact</span><input value={formState.emergency_contact_name} onChange={(event) => updateField('emergency_contact_name', event.target.value)} /></label>
              <label><span>Emergency phone</span><input value={formState.emergency_contact_phone} onChange={(event) => updateField('emergency_contact_phone', event.target.value)} /></label>
              <label><span>National ID</span><input value={formState.national_id} onChange={(event) => updateField('national_id', event.target.value)} /></label>
              <label><span>Insurance policy</span><input value={formState.insurance_policy_number} onChange={(event) => updateField('insurance_policy_number', event.target.value)} /></label>
              <label><span>Version</span><input type="number" min="1" value={version} onChange={(event) => setVersion(Number(event.target.value))} /></label>
              <label className="notes-field"><span>Notes</span><textarea rows={4} value={formState.notes} onChange={(event) => updateField('notes', event.target.value)} /></label>
            </div>

            <div className="action-row">
              <button type="submit" disabled={loading}>Create patient</button>
              <button type="button" disabled={loading} onClick={handleUpdate}>
                Update patient
              </button>
              <button type="button" className="secondary-button" disabled={loading} onClick={handleLookup}>
                View patient
              </button>
            </div>
          </form>
        </div>

        <div className="panel result-panel">
          <h2>Response trace</h2>
          <div className="result-meta">
            <span>Status: {result?.status ?? 'Idle'}</span>
            <span>Correlation: {result?.correlationId ?? correlationId}</span>
          </div>
          <pre>{JSON.stringify(result?.payload ?? { message: 'No request sent yet.' }, null, 2)}</pre>
        </div>
      </section>
    </main>
  )
}

export default App