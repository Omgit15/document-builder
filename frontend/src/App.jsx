import { useEffect, useMemo, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import {
  BriefcaseBusiness,
  FileText,
  Layers3,
  Sparkles,
  WandSparkles,
  CircleCheckBig,
  BrainCircuit,
  ShieldCheck,
  AlertTriangle,
} from 'lucide-react'
import './index.css'

function App() {
  const API_BASE = 'http://localhost:8000'
  const overviewTabs = useMemo(
    () => ['Key Data', 'Work Packages', 'Agreement', 'Security & Safety', 'EX', 'Links', 'All'],
    [],
  )
  const tabs = useMemo(
    () => [
      { key: 'Project', icon: BriefcaseBusiness, subtitle: 'Select active project' },
      { key: 'Skills', icon: BrainCircuit, subtitle: 'Configure generation skills' },
      { key: 'Context', icon: Layers3, subtitle: 'Add supporting details' },
      { key: 'Generate', icon: WandSparkles, subtitle: 'Build IPP output' },
      { key: 'Review', icon: FileText, subtitle: 'Validate before sharing' },
    ],
    [],
  )
  const [activeTab, setActiveTab] = useState('Project')
  const [documentType, setDocumentType] = useState('Integrated Project Plan (IPP)')
  const [selectedProject, setSelectedProject] = useState('')
  const [projectLoaded, setProjectLoaded] = useState(false)
  const [additionalContext, setAdditionalContext] = useState('')
  const [generated, setGenerated] = useState(false)
  const [projects, setProjects] = useState([])
  const [projectContext, setProjectContext] = useState({})
  const [generatedArtifact, setGeneratedArtifact] = useState({
    filePath: '',
    sections: [],
  })
  const [validation, setValidation] = useState(null)
  const [skillsPipeline, setSkillsPipeline] = useState([])
  const [enabledSkills, setEnabledSkills] = useState([])
  const [skillsReady, setSkillsReady] = useState(false)
  const [skillsSpecUrl, setSkillsSpecUrl] = useState('https://agentskills.io/specification')
  const [expandedSkill, setExpandedSkill] = useState(null)
  const [skillInstructions, setSkillInstructions] = useState({})
  const [overviewTab, setOverviewTab] = useState('Key Data')
  const [selectedSection, setSelectedSection] = useState('')
  const [reviewPrompt, setReviewPrompt] = useState('')
  const [reviewResult, setReviewResult] = useState(null)
  const [reviewViewMode, setReviewViewMode] = useState('section')
  const [generationMode, setGenerationMode] = useState('sequential')
  const [reviewDraft, setReviewDraft] = useState('')
  const [busy, setBusy] = useState({
    projects: true,
    loadProject: false,
    generate: false,
    review: false,
    applyReview: false,
  })
  const [error, setError] = useState('')
  const reviewSectionRefs = useRef({})
  const reviewPromptRef = useRef(null)

  useEffect(() => {
    const loadProjects = async () => {
      try {
        setBusy((prev) => ({ ...prev, projects: true }))
        setError('')
        const response = await fetch(`${API_BASE}/projects`)
        if (!response.ok) {
          throw new Error('Could not fetch project list.')
        }
        const data = await response.json()
        setProjects(data.projects || [])
      } catch (err) {
        setError(err.message || 'Unable to load projects.')
      } finally {
        setBusy((prev) => ({ ...prev, projects: false }))
      }
    }

    loadProjects()
  }, [])

  useEffect(() => {
    const loadSkills = async () => {
      try {
        const response = await fetch(
          `${API_BASE}/skills?document_type=${encodeURIComponent(documentType)}`,
        )
        if (!response.ok) return
        const data = await response.json()
        const pipeline = data.pipeline || []
        setSkillsPipeline(pipeline)
        setEnabledSkills(pipeline.map((skill) => skill.id))
        if (data.spec_url) setSkillsSpecUrl(data.spec_url)
      } catch {
        setSkillsPipeline([])
      }
    }
    loadSkills()
  }, [documentType])

  const handleLoadProject = async () => {
    if (!selectedProject) return
    try {
      setBusy((prev) => ({ ...prev, loadProject: true }))
      setError('')
      setGenerated(false)
      setValidation(null)
      setSkillsReady(false)
      const response = await fetch(`${API_BASE}/projects/${encodeURIComponent(selectedProject)}`)
      if (!response.ok) {
        throw new Error('Could not fetch project details.')
      }
      const data = await response.json()
      setProjectContext({
        ...(data.context || {}),
        document_type: documentType,
      })
      setOverviewTab('Key Data')
      setGeneratedArtifact({ filePath: '', sections: [] })
      setSelectedSection('')
      setReviewPrompt('')
      setReviewResult(null)
      setReviewDraft('')
      setProjectLoaded(true)
    } catch (err) {
      setProjectLoaded(false)
      setProjectContext({})
      setError(err.message || 'Unable to load selected project.')
    } finally {
      setBusy((prev) => ({ ...prev, loadProject: false }))
    }
  }

  const handleGenerate = async () => {
    try {
      setBusy((prev) => ({ ...prev, generate: true }))
      setError('')
      const payload = {
        project_name: selectedProject,
        generation_mode: generationMode,
        context: {
          ...projectContext,
          document_type: documentType,
          additional_context: additionalContext,
          enabled_skills: enabledSkills,
        },
      }
      const response = await fetch(`${API_BASE}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) {
        throw new Error('Document generation failed.')
      }
      const data = await response.json()
      setGeneratedArtifact({
        filePath: data.file_path || '',
        sections: data.sections_summary || [],
      })
      setValidation(data.validation || null)
      setSelectedSection(data.sections_summary?.[0]?.title || '')
      setReviewViewMode('section')
      setReviewPrompt('')
      setReviewDraft('')
      setReviewResult(null)
      setGenerated(true)
    } catch (err) {
      setGenerated(false)
      setError(err.message || 'Unable to generate document.')
    } finally {
      setBusy((prev) => ({ ...prev, generate: false }))
    }
  }

  const handleReviewSection = async () => {
    if (!selectedSection || !reviewPrompt.trim() || !generatedArtifact.filePath) return
    try {
      setBusy((prev) => ({ ...prev, review: true }))
      setError('')
      const response = await fetch(`${API_BASE}/review-section-preview`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          file_path: generatedArtifact.filePath,
          section_name: selectedSection,
          review_prompt: reviewPrompt,
          context: {
            ...projectContext,
            additional_context: additionalContext,
          },
        }),
      })
      if (!response.ok) {
        throw new Error('Section review update failed.')
      }
      const data = await response.json()
      setReviewDraft(data.proposed_text || '')
      setReviewResult({
        previous: data.previous_text || '',
        updated: data.proposed_text || '',
        sectionName: data.section_name || selectedSection,
      })
    } catch (err) {
      setError(err.message || 'Unable to review section.')
    } finally {
      setBusy((prev) => ({ ...prev, review: false }))
    }
  }

  const handleApplySectionUpdate = async () => {
    if (!selectedSection || !reviewDraft.trim() || !generatedArtifact.filePath) return
    try {
      setBusy((prev) => ({ ...prev, applyReview: true }))
      setError('')
      const response = await fetch(`${API_BASE}/apply-section-update`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          file_path: generatedArtifact.filePath,
          section_name: selectedSection,
          updated_text: reviewDraft,
        }),
      })
      if (!response.ok) {
        throw new Error('Applying section update failed.')
      }
      const data = await response.json()
      setGeneratedArtifact({
        filePath: data.file_path || generatedArtifact.filePath,
        sections: data.sections_summary || generatedArtifact.sections,
      })
      setReviewResult({
        previous: data.previous_text || '',
        updated: data.updated_text || '',
        sectionName: data.section_name || selectedSection,
      })
    } catch (err) {
      setError(err.message || 'Unable to apply section update.')
    } finally {
      setBusy((prev) => ({ ...prev, applyReview: false }))
    }
  }

  const selectedTabConfig = tabs.find((tab) => tab.key === activeTab)
  const tabStatusBadges = useMemo(() => {
    if (activeTab === 'Generate') {
      if (!projectLoaded || !skillsReady) return [{ label: 'Complete Prior Steps', on: false }]
      if (busy.generate) return [{ label: 'Generating Baseline IPP', on: true }]
      if (generated && validation) {
        return [
          { label: 'Baseline IPP Generated', on: true },
          {
            label: `Quality ${validation.score}/10`,
            on: validation.passed || validation.score >= 8.5,
          },
        ]
      }
      if (generated) return [{ label: 'Baseline IPP Generated', on: true }]
      return [{ label: 'Ready to Generate', on: true }]
    }

    if (activeTab === 'Skills') {
      if (!projectLoaded) return [{ label: 'Load Project First', on: false }]
      if (skillsReady) return [{ label: `${enabledSkills.length} Skills Active`, on: true }]
      return [{ label: 'Confirm Skill Pipeline', on: projectLoaded }]
    }

    if (activeTab === 'Context') {
      if (!projectLoaded) return [{ label: 'Select Project First', on: false }]
      if (!skillsReady) return [{ label: 'Confirm Skills First', on: false }]
      if (additionalContext.trim()) return [{ label: 'Context Added', on: true }]
      return [{ label: 'Add Context Notes', on: true }]
    }

    if (activeTab === 'Review') {
      return [
        {
          label: generatedArtifact.sections.length > 0 ? 'Sections Ready for Review' : 'Generate Baseline First',
          on: generatedArtifact.sections.length > 0,
        },
      ]
    }

    return [{ label: projectLoaded ? 'Project Loaded' : 'Project Not Loaded', on: projectLoaded }]
  }, [
    activeTab,
    additionalContext,
    busy.generate,
    generated,
    generatedArtifact.sections.length,
    enabledSkills.length,
    projectLoaded,
    skillsReady,
    validation,
  ])

  const toggleSkill = (skillId) => {
    setEnabledSkills((prev) => {
      if (prev.includes(skillId)) {
        if (prev.length <= 1) return prev
        return prev.filter((id) => id !== skillId)
      }
      return [...prev, skillId]
    })
    setSkillsReady(false)
  }

  const loadSkillInstructions = async (skillName) => {
    if (skillInstructions[skillName]) {
      setExpandedSkill(expandedSkill === skillName ? null : skillName)
      return
    }
    try {
      const response = await fetch(
        `${API_BASE}/skills/${encodeURIComponent(skillName)}?activate=true`,
      )
      if (!response.ok) return
      const data = await response.json()
      setSkillInstructions((prev) => ({
        ...prev,
        [skillName]: data.instructions || '',
      }))
      setExpandedSkill(skillName)
    } catch {
      /* ignore */
    }
  }
  const riskSignals = useMemo(
    () => [
      { label: 'Overall Rating', value: projectContext.criticality },
      {
        label: 'Confidentiality',
        value: projectContext?.raw_fields?.CONFIDENTIALITY,
      },
      { label: 'Integrity', value: projectContext?.raw_fields?.INTEGRITY },
      { label: 'Availability', value: projectContext?.raw_fields?.AVAILABLITY },
    ],
    [projectContext],
  )
  const overviewRows = useMemo(() => {
    const tabSections = projectContext?.tab_sections || {}
    const mappedRows = tabSections[overviewTab] || []
    if (overviewTab !== 'All' && mappedRows.length > 0) {
      return mappedRows
    }

    const rawFields = projectContext?.raw_fields || {}
    const entries = Object.entries(rawFields).map(([label, value]) => ({
      label,
      value: value || '-',
    }))

    const groups = {
      'Key Data': ['project', 'sap', 'customer', 'manager', 'status', 'quality', 'critical', 'domain'],
      'Work Packages': ['work package', 'wp', 'deliverable', 'scope', 'lifecycle', 'process'],
      Agreement: ['agreement', 'contract', 'billing', 'price', 'volume', 'commercial', 'terms'],
      'Security & Safety': ['security', 'safety', 'acp', 'cyber', 'confidential', 'integrity'],
      EX: ['export', 'country', 'restriction', 'dual use', 'encryption', 'content'],
      Links: ['link', 'url', 'sharepoint', 'hardlink', 'document', 'folder', 'template'],
    }

    if (overviewTab === 'All') {
      return entries
    }

    const keywords = groups[overviewTab] || []
    const filtered = entries.filter((item) => {
      const lookup = `${item.label} ${item.value}`.toLowerCase()
      return keywords.some((word) => lookup.includes(word))
    })

    return filtered
  }, [overviewTab, projectContext])
  const selectedSectionContent = useMemo(() => {
    const match = generatedArtifact.sections.find((section) => section.title === selectedSection)
    return match?.full_text || match?.preview || ''
  }, [generatedArtifact.sections, selectedSection])

  useEffect(() => {
    if (activeTab !== 'Review' || !selectedSection) return
    const node = reviewSectionRefs.current[selectedSection]
    if (node && typeof node.scrollIntoView === 'function') {
      node.scrollIntoView({ behavior: 'smooth', block: 'start' })
    }
  }, [activeTab, selectedSection])

  useEffect(() => {
    if (activeTab !== 'Review' || !selectedSection) return
    if (reviewPromptRef.current && typeof reviewPromptRef.current.focus === 'function') {
      reviewPromptRef.current.focus()
    }
  }, [activeTab, selectedSection])

  const renderTabBody = () => {
    if (activeTab === 'Project') {
      return (
        <section className="card">
          <div className="card-head">
            <h2>Project Workspace</h2>
            <p>Select document type and project to continue to context and generation steps.</p>
          </div>
          <div className="input-grid">
            <label className="field">
              <span>Document Type</span>
              <select
                value={documentType}
                onChange={(event) => setDocumentType(event.target.value)}
                disabled={busy.loadProject}
              >
                <option value="Integrated Project Plan (IPP)">Integrated Project Plan (IPP)</option>
                <option value="Configuration Plan">Configuration Plan</option>
                <option value="Risk & Opportunity Plan">Risk & Opportunity Plan</option>
                <option value="Training Plan">Training Plan</option>
                <option value="Test Plan">Test Plan</option>
              </select>
            </label>
            <label className="field">
              <span>Choose Project</span>
              <select
                value={selectedProject}
                onChange={(event) => {
                  setSelectedProject(event.target.value)
                  setProjectLoaded(false)
                  setProjectContext({})
                }}
                disabled={busy.projects}
              >
                <option value="">
                  {busy.projects ? 'Loading projects...' : 'Select a project...'}
                </option>
                {projects.map((project) => (
                  <option key={project} value={project}>
                    {project}
                  </option>
                ))}
              </select>
            </label>
            <button
              type="button"
              className="cta"
              disabled={!selectedProject || busy.loadProject}
              onClick={handleLoadProject}
            >
              {busy.loadProject ? 'Loading...' : 'Load Project Data'}
            </button>
          </div>

          <div className={`status-chip ${projectLoaded ? 'ready' : 'idle'}`}>
            {projectLoaded ? 'Project data loaded' : 'No project loaded'}
          </div>
          <div className="doc-type-chip">
            Selected document type: <strong>{documentType}</strong>
          </div>
          {projectLoaded && (
            <div className="context-actions">
              <button type="button" className="cta" onClick={() => setActiveTab('Skills')}>
                Continue to Skills
              </button>
            </div>
          )}

          <div className="overview-card">
            <div className="overview-top">
              <div>
                <p className="eyebrow">Project Overview</p>
                <h3>{projectContext.project_name || 'Select a project to preview details'}</h3>
              </div>
              <Sparkles size={18} />
            </div>
            <div className="details-grid">
              <Detail label="Customer" value={projectLoaded ? projectContext.customer : '-'} />
              <Detail label="Criticality" value={projectLoaded ? projectContext.criticality : '-'} />
              <Detail label="Domain" value={projectLoaded ? projectContext.domain : '-'} />
              <Detail
                label="Delivery Model"
                value={projectLoaded ? projectContext.delivery_model : '-'}
              />
              <Detail label="Team Size" value={projectLoaded ? projectContext.team_size : '-'} />
              <Detail
                label="Process Category"
                value={projectLoaded ? projectContext.process_category : '-'}
              />
            </div>
            <div className="scope-box">
              <h4>Project Scope</h4>
              <p>
                {projectLoaded
                  ? projectContext.project_scope
                  : 'Project scope preview appears here once project data is loaded.'}
              </p>
            </div>

            <div className="signal-strip">
              {riskSignals.map((signal) => (
                <SignalPill key={signal.label} label={signal.label} value={projectLoaded ? signal.value : '-'} />
              ))}
            </div>

            <div className="section-head">
              <h4>Detailed Project Overview</h4>
              <p>NewPar-style tabbed view using fields from IPMS dump</p>
            </div>

            <div className="inner-tabs" role="tablist" aria-label="Project detail categories">
              {overviewTabs.map((tab) => (
                <button
                  key={tab}
                  type="button"
                  className={`inner-tab ${overviewTab === tab ? 'active' : ''}`}
                  onClick={() => setOverviewTab(tab)}
                >
                  {tab}
                </button>
              ))}
            </div>

            <div className="fields-grid">
              {!projectLoaded && (
                <div className="empty-state">Load a project to view tab-level project details.</div>
              )}

              {projectLoaded && overviewRows.length === 0 && (
                <div className="empty-state">No mapped fields for this tab in the current dump.</div>
              )}

              {projectLoaded &&
                overviewRows.map((row) => (
                  <div key={`${row.label}-${row.value}`} className="field-row">
                    <p>{row.label}</p>
                    <span>{row.value}</span>
                  </div>
                ))}
            </div>
          </div>
        </section>
      )
    }

    if (activeTab === 'Skills') {
      return (
        <section className="card">
          <div className="card-head">
            <h2>Generation Skills</h2>
            <p>
              Configure the skill pipeline for <strong>{documentType}</strong>. Skills follow the{' '}
              <a href={skillsSpecUrl} target="_blank" rel="noreferrer" className="spec-link">
                agentskills.io
              </a>{' '}
              open format (<code>skills/&lt;name&gt;/SKILL.md</code>).
            </p>
          </div>

          {!projectLoaded && (
            <div className="empty-state">Load a project on the Project tab to configure skills.</div>
          )}

          {projectLoaded && (
            <>
              <div className="skills-pipeline">
                {skillsPipeline.length === 0 && (
                  <div className="empty-state">Loading skill configuration...</div>
                )}
                {skillsPipeline.map((skill, index) => {
                  const enabled = enabledSkills.includes(skill.id)
                  return (
                    <div
                      key={skill.id}
                      className={`skill-card ${enabled ? 'enabled' : 'disabled'}`}
                    >
                      <div className="skill-card-top">
                        <span className="skill-order">{index + 1}</span>
                        <div>
                          <h3>{skill.name}</h3>
                          <p className="skill-id">{skill.id}</p>
                        </div>
                        <button
                          type="button"
                          className={`skill-toggle ${enabled ? 'on' : ''}`}
                          onClick={() => toggleSkill(skill.id)}
                          aria-pressed={enabled}
                        >
                          {enabled ? 'Active' : 'Off'}
                        </button>
                      </div>
                      <p>{skill.description}</p>
                      <div className="skill-meta-row">
                        <span className="skill-format-badge">agentskills.io</span>
                        {skill.license && (
                          <span className="skill-tag">{skill.license}</span>
                        )}
                      </div>
                      {skill.section_types?.length > 0 && (
                        <div className="skill-tags">
                          {skill.section_types.map((type) => (
                            <span key={type} className="skill-tag">
                              {type}
                            </span>
                          ))}
                        </div>
                      )}
                      <button
                        type="button"
                        className="skill-view-btn"
                        onClick={() => loadSkillInstructions(skill.id)}
                      >
                        {expandedSkill === skill.id ? 'Hide' : 'View'} SKILL.md instructions
                      </button>
                      {expandedSkill === skill.id && skillInstructions[skill.id] && (
                        <pre className="skill-instructions-preview">
                          {skillInstructions[skill.id].slice(0, 1200)}
                          {skillInstructions[skill.id].length > 1200 ? '\n…' : ''}
                        </pre>
                      )}
                    </div>
                  )
                })}
              </div>

              <div className="skills-footnote">
                <ShieldCheck size={16} />
                <span>
                  PM and Compliance skills enrich context and apply tailoring rules. Review Audit runs
                  after generation and produces the quality score on the Generate tab.
                </span>
              </div>

              <div className="context-actions">
                <button
                  type="button"
                  className="cta"
                  disabled={enabledSkills.length === 0}
                  onClick={() => {
                    setSkillsReady(true)
                    setActiveTab('Context')
                  }}
                >
                  Confirm Skills &amp; Continue to Context
                </button>
              </div>
            </>
          )}
        </section>
      )
    }

    if (activeTab === 'Context') {
      return (
        <section className="card">
          <div className="card-head">
            <h2>Additional Context</h2>
            <p>Keep this field connected to your current feature flow during integration.</p>
          </div>
          <label className="field">
            <span>Additional Context</span>
            <textarea
              rows={8}
              placeholder="Add background, constraints, and key assumptions..."
              value={additionalContext}
              onChange={(event) => setAdditionalContext(event.target.value)}
              disabled={!projectLoaded || !skillsReady}
            />
          </label>
          {!projectLoaded && <p className="hint">Select and load a project first.</p>}
          {projectLoaded && !skillsReady && (
            <p className="hint">Confirm your skill pipeline on the Skills tab first.</p>
          )}
          <div className="context-actions">
            <button
              type="button"
              className="cta"
              disabled={!projectLoaded || !skillsReady}
              onClick={() => setActiveTab('Generate')}
            >
              Continue to Generate
            </button>
          </div>
        </section>
      )
    }

    if (activeTab === 'Generate') {
      return (
        <section className="card card-centered">
          <div className="card-head center">
            <h2>Generate IPP Document</h2>
            <p>
              Generate a baseline document for <strong>{documentType}</strong> using selected
              project data, active skills, and PM context.
            </p>
          </div>
          {!skillsReady && projectLoaded && (
            <p className="hint">Confirm skills on the Skills tab before generating.</p>
          )}
          <div className="mode-toggle">
            <button
              type="button"
              className={`mode-btn ${generationMode === 'sequential' ? 'active' : ''}`}
              disabled={busy.generate}
              onClick={() => setGenerationMode('sequential')}
            >
              Demo Safe (Sequential)
            </button>
            <button
              type="button"
              className={`mode-btn ${generationMode === 'parallel' ? 'active' : ''}`}
              disabled={busy.generate}
              onClick={() => setGenerationMode('parallel')}
            >
              Fast Mode (Parallel)
            </button>
          </div>
          <button
            type="button"
            className="cta large"
            disabled={!projectLoaded || !skillsReady || busy.generate}
            onClick={handleGenerate}
          >
            {busy.generate ? (
              <span className="btn-inline-loader">
                <span className="spinner" />
                <span>Generating...</span>
              </span>
            ) : (
              `Generate ${documentType}`
            )}
          </button>
          {busy.generate && (
            <div className="gen-progress" aria-hidden="true">
              <div className="gen-progress-track" />
            </div>
          )}
          {generated && (
            <div className="success">
              <CircleCheckBig size={18} />
              <span>Baseline IPP generated successfully</span>
            </div>
          )}

          {validation && (
            <div className={`validation-panel ${validation.passed ? 'pass' : 'warn'}`}>
              <div className="validation-score-ring">
                <strong>{validation.score ?? '—'}</strong>
                <span>/ 10</span>
              </div>
              <div className="validation-body">
                <h3>
                  {validation.passed ? (
                    <>
                      <ShieldCheck size={18} /> Quality check passed
                    </>
                  ) : (
                    <>
                      <AlertTriangle size={18} /> Quality review recommended
                    </>
                  )}
                </h3>
                <p className="validation-target">
                  Demo target: <strong>8.5 / 10</strong>
                  {(validation.score ?? 0) >= 8.5 ? ' — threshold met' : ' — below threshold'}
                </p>
                {validation.issues?.length > 0 && (
                  <div className="validation-list">
                    <p className="list-label">Issues</p>
                    <ul>
                      {validation.issues.slice(0, 4).map((issue) => (
                        <li key={issue}>{issue}</li>
                      ))}
                    </ul>
                  </div>
                )}
                {validation.suggestions?.length > 0 && (
                  <div className="validation-list">
                    <p className="list-label">Suggestions</p>
                    <ul>
                      {validation.suggestions.slice(0, 3).map((item) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          )}
          {generatedArtifact.filePath && (
            <a
              className="download-link"
              href={`${API_BASE}/download-document?file_path=${encodeURIComponent(generatedArtifact.filePath)}`}
              target="_blank"
              rel="noreferrer"
            >
              Download Generated Document
            </a>
          )}

          {generatedArtifact.sections.length > 0 && (
            <div className="section-overview">
              <h3>Baseline document is ready for iterative review.</h3>
              <p className="review-hint">
                Open the <strong>Review</strong> tab to read full section content, generate targeted
                improvements, and apply accepted changes to the baseline document.
              </p>
              <button type="button" className="cta" onClick={() => setActiveTab('Review')}>
                Continue to Review
              </button>
            </div>
          )}
        </section>
      )
    }

    return (
      <section className="card">
        <div className="card-head">
          <h2>Review</h2>
          <p>Read section content, draft targeted improvements, and apply accepted updates.</p>
        </div>

        {!generatedArtifact.sections.length && (
          <div className="review-placeholder">
            Generate a baseline IPP first to enable section-level review.
          </div>
        )}

        {generatedArtifact.sections.length > 0 && (
          <>
            <div className="review-controls">
              <div className="preview-mode-switch">
                <button
                  type="button"
                  className={`inner-tab ${reviewViewMode === 'full' ? 'active' : ''}`}
                  onClick={() => setReviewViewMode('full')}
                >
                  Full Document Preview
                </button>
                <button
                  type="button"
                  className={`inner-tab ${reviewViewMode === 'section' ? 'active' : ''}`}
                  onClick={() => setReviewViewMode('section')}
                >
                  Section by Section
                </button>
              </div>

              {reviewViewMode === 'section' && (
                <label className="field section-picker">
                  <span>Select Section</span>
                  <select
                    value={selectedSection}
                    onChange={(event) => {
                      setSelectedSection(event.target.value)
                      setReviewPrompt('')
                      setReviewDraft('')
                      setReviewResult(null)
                    }}
                  >
                    {generatedArtifact.sections.map((section) => (
                      <option key={section.title} value={section.title}>
                        {section.title}
                      </option>
                    ))}
                  </select>
                </label>
              )}
            </div>

            <div className="review-workspace">
              <div className="doc-reader review-reader">
                {reviewViewMode === 'full' &&
                  generatedArtifact.sections.map((section) => (
                    <article
                      key={section.title}
                      ref={(node) => {
                        reviewSectionRefs.current[section.title] = node
                      }}
                      className={`reader-section ${section.title === selectedSection ? 'active' : ''}`}
                    >
                      <h4>{section.title}</h4>
                      <p>{section.full_text || section.preview || 'No content available.'}</p>
                    </article>
                  ))}

                {reviewViewMode === 'section' && (
                  <article className="reader-section active">
                    <h4>{selectedSection || 'No section selected'}</h4>
                    <p>{selectedSectionContent || 'No content available for selected section.'}</p>
                  </article>
                )}
              </div>

              <div className="review-editor">
                <label className="field review-field">
                  <span>Improvement Prompt</span>
                  <textarea
                    ref={reviewPromptRef}
                    rows={6}
                    placeholder="Write a specific improvement request for the selected section..."
                    value={reviewPrompt}
                    onChange={(event) => setReviewPrompt(event.target.value)}
                  />
                </label>

                <button
                  type="button"
                  className="cta"
                  disabled={!selectedSection || !reviewPrompt.trim() || busy.review}
                  onClick={handleReviewSection}
                >
                  {busy.review ? 'Generating preview...' : 'Preview Improvement'}
                </button>

                {reviewResult && (
                  <div className="review-results">
                    <div className="review-col">
                      <h4>Before ({reviewResult.sectionName})</h4>
                      <p>{reviewResult.previous || 'No previous text found.'}</p>
                    </div>
                    <div className="review-col">
                      <h4>Proposed Update ({reviewResult.sectionName})</h4>
                      <p>{reviewDraft || reviewResult.updated || 'No updated text found.'}</p>
                    </div>
                  </div>
                )}

                <div className="review-actions">
                  <button
                    type="button"
                    className="cta"
                    disabled={!reviewDraft.trim() || busy.applyReview}
                    onClick={handleApplySectionUpdate}
                  >
                    {busy.applyReview ? 'Applying to baseline...' : 'Apply Update to Baseline'}
                  </button>
                  <a
                    className="download-link"
                    href={`${API_BASE}/download-document?file_path=${encodeURIComponent(generatedArtifact.filePath)}`}
                    target="_blank"
                    rel="noreferrer"
                  >
                    Download Updated Document
                  </a>
                </div>
              </div>
            </div>
          </>
        )}
      </section>
    )
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand">
          <div className="brand-dot" />
          <div>
            <p className="brand-title">GenAI IPP Builder</p>
            <p className="brand-sub">Product Demo UI</p>
          </div>
        </div>
        <nav className="tab-nav" aria-label="Primary">
          {tabs.map((tab) => {
            const Icon = tab.icon
            const isActive = tab.key === activeTab
            return (
              <button
                key={tab.key}
                type="button"
                className={`tab-btn ${isActive ? 'active' : ''}`}
                onClick={() => setActiveTab(tab.key)}
              >
                <Icon size={16} />
                <span>{tab.key}</span>
              </button>
            )
          })}
        </nav>
      </header>

      <section className="page-head">
        <div>
          <p className="eyebrow">Workflow</p>
          <h1>{selectedTabConfig?.key}</h1>
          <p className="subtle">{selectedTabConfig?.subtitle}</p>
        </div>
        <div className="pill-row">
          {tabStatusBadges.map((badge) => (
            <span key={badge.label} className={`mini-pill ${badge.on ? 'on' : ''}`}>
              {badge.label}
            </span>
          ))}
        </div>
      </section>

      <motion.div
        key={activeTab}
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.2, ease: 'easeOut' }}
      >
        {error && <div className="error-banner">{error}</div>}
        {renderTabBody()}
      </motion.div>
    </main>
  )
}

function Detail({ label, value }) {
  return (
    <div className="detail-item">
      <p>{label}</p>
      <span>{value}</span>
    </div>
  )
}

function getSignalTone(value) {
  const text = String(value || '').toLowerCase()
  if (!text || text === '-') return 'neutral'
  const numeric = Number.parseFloat(text)
  if (!Number.isNaN(numeric)) {
    if (numeric <= 0) return 'good'
    if (numeric <= 1) return 'warn'
    return 'bad'
  }
  if (text.includes('low') || text.includes('green') || text.includes('approved') || text === '1') {
    return 'good'
  }
  if (text.includes('high') || text.includes('red') || text === '3') {
    return 'bad'
  }
  if (text.includes('medium') || text.includes('amber') || text.includes('yellow') || text === '2') {
    return 'warn'
  }
  return 'neutral'
}

function formatSignalValue(value) {
  const text = String(value || '').trim()
  if (!text || text === '-') return '-'
  const numeric = Number.parseFloat(text)
  if (Number.isNaN(numeric)) return text
  if (numeric <= 0) return 'Low (0)'
  if (numeric <= 1) return 'Medium (1)'
  return 'High (2)'
}

function SignalPill({ label, value }) {
  const tone = getSignalTone(value)
  return (
    <div className={`signal-pill ${tone}`}>
      <p>{label}</p>
      <div>
        <span className="signal-dot" />
        <strong>{formatSignalValue(value)}</strong>
      </div>
    </div>
  )
}

export default App
