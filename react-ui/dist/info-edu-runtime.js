const appState = {
  userId: 1,
  exam: 'UPSC',
  search: '',
  status: '',
  subjects: [],
  selectedSubject: null,
  chapters: [],
  selectedChapter: null,
  topics: [],
  questions: [],
  chapterEntries: {},
  openCatalogChapters: {},
  entryResources: {},
  openEntryCards: {},
  activeResourceDetail: null,
  resourceBackScreen: 'subjects',
};

const MOCK_DATA = {
  subjects: [
    {
      id: 1,
      name: 'Indian Polity',
      exam_id: 'UPSC',
      icon: '⚖️',
      priority_level: 'High Priority',
      supported_exams: ['UPSC CSE', 'SSC', 'TNPSC'],
      preview_points: ['Constitution — History & Features', 'Fundamental Rights & Duties', 'Parliament & State Legislature'],
      accent_color: '#4F46E5',
      chapter_count: 24,
      topic_count: 312,
      progress_percent: 65,
      action_label: 'Continue',
      is_bookmarked: true,
    },
    {
      id: 2,
      name: 'Indian History',
      exam_id: 'UPSC',
      icon: '📜',
      priority_level: 'High Priority',
      supported_exams: ['UPSC CSE', 'TNPSC', 'RRB'],
      preview_points: ['Ancient India — Indus Valley', 'Medieval India — Delhi Sultanate', 'Modern India — British Period'],
      accent_color: '#10B981',
      chapter_count: 38,
      topic_count: 520,
      progress_percent: 48,
      action_label: 'Continue',
      is_bookmarked: false,
    },
    {
      id: 3,
      name: 'Indian Geography',
      exam_id: 'SSC',
      icon: '🗺️',
      priority_level: 'Medium Priority',
      supported_exams: ['UPSC', 'RRB', 'SSC'],
      preview_points: ['Physical Features of India', 'Rivers, Dams & Water Bodies', 'Climate, Rainfall & Seasons'],
      accent_color: '#0EA5E9',
      chapter_count: 28,
      topic_count: 380,
      progress_percent: 30,
      action_label: 'Continue',
      is_bookmarked: false,
    },
    {
      id: 4,
      name: 'Indian Economy',
      exam_id: 'UPSC',
      icon: '💰',
      priority_level: 'High Priority',
      supported_exams: ['UPSC CSE', 'Banking', 'SSC'],
      preview_points: ['National Income & GDP', 'Five Year Plans & NITI Aayog', 'Banking & Financial System'],
      accent_color: '#F59E0B',
      chapter_count: 22,
      topic_count: 290,
      progress_percent: 22,
      action_label: 'Start',
      is_bookmarked: false,
    },
    {
      id: 5,
      name: 'Environment & Ecology',
      exam_id: 'UPSC',
      icon: '🌿',
      priority_level: 'Medium Priority',
      supported_exams: ['UPSC CSE', 'State PSC'],
      preview_points: ['Biodiversity & Conservation', 'Environmental Laws & Acts', 'Climate Change & Summits'],
      accent_color: '#8B5CF6',
      chapter_count: 16,
      topic_count: 220,
      progress_percent: 15,
      action_label: 'Start',
      is_bookmarked: false,
    },
    {
      id: 6,
      name: 'Science & Technology',
      exam_id: 'UPSC',
      icon: '🔬',
      priority_level: 'Medium Priority',
      supported_exams: ['UPSC CSE', 'SSC', 'RRB'],
      preview_points: ['Space Technology — ISRO', 'Defence & Nuclear Programs', 'Biotechnology & Health'],
      accent_color: '#F43F5E',
      chapter_count: 18,
      topic_count: 240,
      progress_percent: 8,
      action_label: 'Start',
      is_bookmarked: false,
    },
  ],
  chaptersBySubject: {
    1: [
      { id: 101, subject_id: 1, title: 'Fundamental Rights', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 65 },
      { id: 102, subject_id: 1, title: 'Directive Principles', resource_summary: '3 topics', topic_count: 3, total_topics: 3, progress_percent: 40 },
      { id: 103, subject_id: 1, title: 'Parliament', resource_summary: '5 topics', topic_count: 5, total_topics: 5, progress_percent: 20 },
    ],
    2: [
      { id: 201, subject_id: 2, title: 'Ancient India', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 55 },
      { id: 202, subject_id: 2, title: 'Modern India', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 35 },
    ],
    3: [
      { id: 301, subject_id: 3, title: 'Physical Geography', resource_summary: '3 topics', topic_count: 3, total_topics: 3, progress_percent: 30 },
      { id: 302, subject_id: 3, title: 'Indian Climate', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 25 },
    ],
    4: [
      { id: 401, subject_id: 4, title: 'National Income', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 22 },
      { id: 402, subject_id: 4, title: 'Banking System', resource_summary: '3 topics', topic_count: 3, total_topics: 3, progress_percent: 18 },
    ],
    5: [
      { id: 501, subject_id: 5, title: 'Biodiversity', resource_summary: '3 topics', topic_count: 3, total_topics: 3, progress_percent: 15 },
      { id: 502, subject_id: 5, title: 'Climate Change', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 12 },
    ],
    6: [
      { id: 601, subject_id: 6, title: 'Space Tech', resource_summary: '3 topics', topic_count: 3, total_topics: 3, progress_percent: 8 },
      { id: 602, subject_id: 6, title: 'Biotech', resource_summary: '4 topics', topic_count: 4, total_topics: 4, progress_percent: 5 },
    ],
  },
  topicsByChapter: {
    101: [
      { id: 1001, chapter_id: 101, title: 'Introduction to Fundamental Rights', difficulty: 'Easy', is_important: 1, is_completed: 1 },
      { id: 1002, chapter_id: 101, title: 'Right to Equality', difficulty: 'Medium', is_important: 1, is_completed: 1 },
      { id: 1003, chapter_id: 101, title: 'Right to Freedom', difficulty: 'Hard', is_important: 1, is_completed: 0 },
      { id: 1004, chapter_id: 101, title: 'Right to Constitutional Remedies', difficulty: 'Hard', is_important: 1, is_completed: 0 },
    ],
  },
  questionsByChapter: {
    101: [
      { id: 1, topic_id: 1002, chapter_id: 101, question: 'Article 14 is related to?', exam: 'UPSC', year: 2023 },
      { id: 2, topic_id: 1003, chapter_id: 101, question: 'Which right is protected under Article 19?', exam: 'SSC', year: 2022 },
      { id: 3, topic_id: 1004, chapter_id: 101, question: 'Which writ is issued under Article 32?', exam: 'TNPSC', year: 2023 },
    ],
  },
  entriesByChapter: {
    101: [
      { id: 5001, chapter_id: 101, title: 'Core Notes', entry_type: 'document', meta_text: 'Short revision notes', image_url: '' },
      { id: 5002, chapter_id: 101, title: 'Explainer Video', entry_type: 'video', meta_text: 'Concept walkthrough', image_url: '/assets/working/video.svg' },
    ],
  },
  resourcesByEntry: {
    5001: [
      { id: 7001, chapter_entry_id: 5001, title: 'FR Quick Notes', resource_type: 'document', summary: 'One page summary', meta_text: '10 min read', thumbnail_url: '/assets/working/ppt.svg', content_text: 'Fundamental rights ensure civil liberties.' },
    ],
    5002: [
      { id: 7002, chapter_entry_id: 5002, title: 'FR Video Class', resource_type: 'video', summary: 'Video lecture', meta_text: '22 min', thumbnail_url: '/assets/working/video.svg', content_text: 'Video explanation of FR.' },
    ],
  },
  resourceDetailById: {
    7001: {
      resource: { id: 7001, title: 'FR Quick Notes', resource_type: 'document', summary: 'One page summary', meta_text: '10 min read', thumbnail_url: '/assets/working/ppt.svg' },
      article_html: '',
      aside_html: '',
      sections: [
        { heading: 'Overview', body: 'Fundamental Rights are guaranteed in Part III of the Constitution.', image_url: '', bullets: ['Equality before law', 'Freedom protections', 'Remedies under Article 32'] },
      ],
    },
    7002: {
      resource: { id: 7002, title: 'FR Video Class', resource_type: 'video', summary: 'Video lecture', meta_text: '22 min', thumbnail_url: '/assets/working/video.svg' },
      article_html: '',
      aside_html: '',
      sections: [
        { heading: 'What this covers', body: 'Detailed explanation of rights and landmark judgments.', image_url: '', bullets: ['Articles 14-21', 'Reasonable restrictions', 'Writ jurisdiction'] },
      ],
    },
  },
};

function switchScreen(id) {
  document.querySelectorAll('.screen').forEach(s => s.classList.remove('active'));
  document.querySelectorAll('.screen-btn').forEach(b => b.classList.remove('active'));
  document.getElementById('screen-' + id).classList.add('active');
  if (typeof event !== 'undefined' && event && event.target) {
    event.target.classList.add('active');
  }
  window.scrollTo(0, 0);
}

function activateScreenButton(label) {
  document.querySelectorAll('.screen-btn').forEach(b => {
    b.classList.toggle('active', b.textContent.includes(label));
  });
}

function getChildElements(node, tagName) {
  return Array.from(node.children).filter(child => child.tagName === tagName);
}

function getFirstChild(node, tagName) {
  return getChildElements(node, tagName)[0] || null;
}

function getText(node, tagName) {
  const child = getFirstChild(node, tagName);
  return child ? child.textContent : '';
}

function parseItems(parentNode, itemTag) {
  if (!parentNode) return [];
  return getChildElements(parentNode, itemTag);
}

function parseSubjectNode(node) {
  return {
    id: Number(getText(node, 'id') || 0),
    name: getText(node, 'name'),
    exam_id: getText(node, 'exam_id'),
    icon: getText(node, 'icon'),
    total_chapters: Number(getText(node, 'total_chapters') || 0),
    priority_level: getText(node, 'priority_level'),
    supported_exams: parseItems(getFirstChild(node, 'supported_exams'), 'supported_exam').map(item => item.textContent),
    preview_points: parseItems(getFirstChild(node, 'preview_points'), 'preview_point').map(item => item.textContent),
    accent_color: getText(node, 'accent_color'),
    chapter_count: Number(getText(node, 'chapter_count') || 0),
    topic_count: Number(getText(node, 'topic_count') || 0),
    completed_topics: Number(getText(node, 'completed_topics') || 0),
    progress_percent: Number(getText(node, 'progress_percent') || 0),
    learning_status: getText(node, 'learning_status'),
    action_label: getText(node, 'action_label'),
    is_bookmarked: getText(node, 'is_bookmarked') === 'true',
  };
}

function parseChapterNode(node) {
  return {
    id: Number(getText(node, 'id') || 0),
    subject_id: Number(getText(node, 'subject_id') || 0),
    title: getText(node, 'title'),
    resource_summary: getText(node, 'resource_summary'),
    total_topics: Number(getText(node, 'total_topics') || 0),
    topic_count: Number(getText(node, 'topic_count') || 0),
    completed_topics: Number(getText(node, 'completed_topics') || 0),
    progress_percent: Number(getText(node, 'progress_percent') || 0),
  };
}

function parseTopicNode(node) {
  return {
    id: Number(getText(node, 'id') || 0),
    chapter_id: Number(getText(node, 'chapter_id') || 0),
    title: getText(node, 'title'),
    difficulty: getText(node, 'difficulty'),
    is_important: Number(getText(node, 'is_important') || 0),
    is_completed: Number(getText(node, 'is_completed') || 0),
  };
}

function parseQuestionNode(node) {
  return {
    id: Number(getText(node, 'id') || 0),
    topic_id: Number(getText(node, 'topic_id') || 0),
    topic_title: getText(node, 'topic_title'),
    chapter_id: Number(getText(node, 'chapter_id') || 0),
    chapter_title: getText(node, 'chapter_title'),
    question: getText(node, 'question'),
    answer: getText(node, 'answer'),
    year: Number(getText(node, 'year') || 0),
    exam: getText(node, 'exam'),
    options: parseItems(getFirstChild(node, 'options'), 'option').map(item => item.textContent),
  };
}

function parseChapterEntryNode(node) {
  return {
    id: Number(getText(node, 'id') || 0),
    chapter_id: Number(getText(node, 'chapter_id') || 0),
    title: getText(node, 'title'),
    entry_type: getText(node, 'entry_type'),
    meta_text: getText(node, 'meta_text'),
    image_url: getText(node, 'image_url'),
    display_order: Number(getText(node, 'display_order') || 0),
  };
}

function parseEntryResourceNode(node) {
  return {
    id: Number(getText(node, 'id') || 0),
    chapter_entry_id: Number(getText(node, 'chapter_entry_id') || 0),
    title: getText(node, 'title'),
    resource_type: getText(node, 'resource_type'),
    summary: getText(node, 'summary'),
    meta_text: getText(node, 'meta_text'),
    thumbnail_url: getText(node, 'thumbnail_url'),
    content_text: getText(node, 'content_text'),
    display_order: Number(getText(node, 'display_order') || 0),
  };
}

function parseResourceDetailXml(xml) {
  const dataNode = getFirstChild(xml.documentElement, 'data');
  const resourceNode = getFirstChild(dataNode, 'resource');
  const sectionsNode = getFirstChild(dataNode, 'sections');

  return {
    resource: resourceNode
      ? {
          id: Number(getText(resourceNode, 'id') || 0),
          chapter_entry_id: Number(getText(resourceNode, 'chapter_entry_id') || 0),
          title: getText(resourceNode, 'title'),
          resource_type: getText(resourceNode, 'resource_type'),
          summary: getText(resourceNode, 'summary'),
          meta_text: getText(resourceNode, 'meta_text'),
          thumbnail_url: getText(resourceNode, 'thumbnail_url'),
          content_text: getText(resourceNode, 'content_text'),
        }
      : null,
    article_html: getText(dataNode, 'article_html'),
    aside_html: getText(dataNode, 'aside_html'),
    sections: parseItems(sectionsNode, 'section').map((section) => ({
      heading: getText(section, 'heading'),
      body: getText(section, 'body'),
      image_url: getText(section, 'image_url'),
      bullets: parseItems(getFirstChild(section, 'bullets'), 'bullet').map((item) => item.textContent),
    })),
  };
}

async function fetchXml(url, options = {}) {
  const finalUrl = url.includes('?') ? `${url}&_ts=${Date.now()}` : `${url}?_ts=${Date.now()}`;
  const response = await fetch(finalUrl, {
    ...options,
    cache: 'no-store',
    headers: {
      ...(options.headers || {}),
      'Cache-Control': 'no-cache',
      Pragma: 'no-cache',
    },
  });
  if (!response.ok) throw new Error(`Request failed: ${response.status}`);
  const text = await response.text();
  return new DOMParser().parseFromString(text, 'application/xml');
}

function getExamLabel(exam) {
  return exam === 'SSC' ? 'SSC CGL' : exam === 'TNPSC' ? 'TNPSC Group 2' : 'UPSC CSE';
}

function bindQuizOptions() {
  document.querySelectorAll('.quiz-option').forEach(opt => {
    opt.addEventListener('click', function() {
      document.querySelectorAll('.quiz-option').forEach(o => {
        o.classList.remove('selected');
        o.querySelector('.option-letter').style.background = '';
        o.querySelector('.option-letter').style.color = '';
      });
      this.classList.add('selected');
    });
  });
}

function bindTopicAccordion() {
  document.querySelectorAll('.topic-header').forEach(header => {
    header.addEventListener('click', function() {
      const body = this.nextElementSibling;
      const isOpen = this.classList.contains('open');
      document.querySelectorAll('.topic-header').forEach(item => item.classList.remove('open'));
      document.querySelectorAll('.topic-body').forEach(item => item.style.display = 'none');
      if (!isOpen && body && body.classList.contains('topic-body')) {
        this.classList.add('open');
        body.style.display = 'block';
      }
    });
  });

  document.querySelectorAll('.topic-header:not(.open)').forEach(header => {
    const body = header.nextElementSibling;
    if (body && body.classList.contains('topic-body')) body.style.display = 'none';
  });
}

function renderSubjects() {
  const grid = document.getElementById('subjectsGrid');
  const summary = document.getElementById('subjectsSummary');
  const examLabel = document.getElementById('subjectsExamLabel');

  examLabel.textContent = getExamLabel(appState.exam);
  const totalChapters = appState.subjects.reduce((sum, item) => sum + Number(item.chapter_count || 0), 0);
  const totalTopics = appState.subjects.reduce((sum, item) => sum + Number(item.topic_count || 0), 0);
  summary.textContent = `${appState.subjects.length} subjects · ${totalChapters} chapters · ${totalTopics} topics`;

  grid.innerHTML = appState.subjects.map(subject => `
    <div class="subject-card" data-subject-id="${subject.id}">
      <div class="subject-card-header">
        <div class="subject-big-icon" style="background:${subject.accent_color || '#5B4CF0'}22">${subject.icon || '📘'}</div>
        <div>
          <div class="subject-title">${subject.name}</div>
          <div class="subject-subtitle">${subject.chapter_count} chapters · ${subject.topic_count} topics</div>
        </div>
      </div>
      <div class="subject-card-body">
        <div class="subject-meta-row">
          <div class="subject-meta-item">⚖️ <span>${subject.priority_level || 'Medium Priority'}</span></div>
          <div class="subject-meta-item">📌 <span>${(subject.supported_exams || []).join(', ')}</span></div>
        </div>
        <div class="subject-chapter-preview">
          ${(subject.preview_points || []).map(point => `<div class="chapter-preview-item"><span class="chapter-dot"></span>${point}</div>`).join('')}
        </div>
      </div>
      <div class="subject-card-footer">
        <div class="subject-progress-mini">
          <div class="subject-progress-mini-label"><span>Progress</span><span>${subject.progress_percent}%</span></div>
          <div class="progress-bar"><div class="progress-fill" style="width:${subject.progress_percent}%;background:${subject.accent_color || '#5B4CF0'}"></div></div>
        </div>
        <button class="btn-sm ${subject.action_label === 'Continue' ? 'btn-sm-solid' : ''}" onclick="openSubject(${subject.id})">${subject.action_label} →</button>
      </div>
    </div>
  `).join('');
}

function renderChapter() {
  if (!appState.selectedSubject || !appState.selectedChapter) return;

  const subject = appState.selectedSubject;
  const chapter = appState.selectedChapter;
  const completedTopics = appState.topics.filter(topic => Number(topic.is_completed) === 1).length;
  const progressPercent = appState.topics.length ? Math.round((completedTopics / appState.topics.length) * 100) : 0;

  document.getElementById('chapterBreadcrumb').innerHTML = `<span>Subjects</span> / <span>${subject.name}</span> / <span>${chapter.title}</span>`;
  document.getElementById('chapterIcon').textContent = subject.icon || '📘';
  document.getElementById('chapterIcon').style.background = `${subject.accent_color || '#5B4CF0'}22`;
  document.getElementById('chapterTitle').textContent = chapter.title;
  document.getElementById('chapterSubtitle').textContent = `${subject.name} chapter loaded with ${appState.topics.length} topics and ${appState.questions.length} PYQs.`;
  document.getElementById('chapterInfoChips').innerHTML = `
    <div class="chip"><span class="chip-icon">📘</span>${subject.name}</div>
    <div class="chip"><span class="chip-icon">⭐</span>${subject.priority_level || 'Medium Priority'}</div>
    <div class="chip"><span class="chip-icon">📌</span>${(subject.supported_exams || []).join(', ')}</div>
    <div class="chip"><span class="chip-icon">✅</span>${progressPercent}% complete</div>
  `;
  document.getElementById('chapterPicker').innerHTML = appState.chapters.map(item => `
    <button class="btn-sm ${item.id === chapter.id ? 'btn-sm-solid' : ''}" onclick="openChapter(${item.id})">${item.title}</button>
  `).join('');
  document.getElementById('chapterTopicsList').innerHTML = appState.topics.map((topic, index) => {
    const topicQuestions = appState.questions.filter(question => Number(question.topic_id) === Number(topic.id));
    return `
      <div class="topic-section">
        <div class="topic-header ${index === 0 ? 'open' : ''}">
          <div class="topic-number">${String(index + 1).padStart(2, '0')}</div>
          <div class="topic-title">${topic.title}</div>
          <div class="topic-meta-chips">
            <span class="topic-chip chip-${String(topic.difficulty || 'Medium').toLowerCase()}">${topic.difficulty || 'Medium'}</span>
            ${Number(topic.is_important) ? '<span class="topic-chip chip-imp">Important</span>' : ''}
          </div>
          <div class="topic-expand">▼</div>
        </div>
        <div class="topic-body" style="display:${index === 0 ? 'block' : 'none'}">
          <div class="subtopic-list">
            <div class="subtopic-item">
                <div class="subtopic-check ${Number(topic.is_completed) ? 'done' : ''}">${Number(topic.is_completed) ? '✓' : ''}</div>
                <div class="subtopic-title">${topic.title}</div>
                <div class="subtopic-actions">
                  <div class="subtopic-btn">${topicQuestions.length} PYQ</div>
                </div>
              </div>
          </div>
        </div>
      </div>
    `;
  }).join('');
  document.getElementById('chapterRingText').textContent = `${progressPercent}%`;
  document.getElementById('chapterProgressInfo').innerHTML = `
    <div class="progress-info-title">${progressPercent > 0 ? 'In Progress' : 'Not Started'}</div>
    <div class="progress-info-sub">${completedTopics} of ${appState.topics.length} topics done</div>
    <div style="margin-top:8px"><button class="btn-sm btn-sm-solid" style="font-size:11px;padding:5px 12px">Resume →</button></div>
  `;
  document.getElementById('chapterProgressMeta').innerHTML = `
    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-3);margin-bottom:6px"><span>Topics</span><span>${completedTopics}/${appState.topics.length}</span></div>
    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-3);margin-bottom:6px"><span>Questions</span><span>${appState.questions.length}</span></div>
    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-3)"><span>Status</span><span>${progressPercent > 0 ? 'In Progress' : 'Not Started'}</span></div>
  `;
  document.getElementById('chapterExamTags').innerHTML = (subject.supported_exams || []).map((exam, index) => `
    <div class="exam-tag-detail" ${index === 0 ? 'style="color:var(--indigo-lt);border-color:rgba(79,70,229,0.3)"' : ''}>${exam}</div>
  `).join('');
  document.getElementById('chapterPyqList').innerHTML = appState.questions.slice(0, 6).map(question => `
    <div class="pyq-item">
      <div class="pyq-year">${question.exam || 'Exam'} ${question.year || ''}</div>
      ${question.question}
    </div>
  `).join('') || '<div class="pyq-item"><div class="pyq-year">No PYQ</div>No questions found for this chapter.</div>';

  bindTopicAccordion();
}

function renderChapterCatalog() {
  if (!appState.selectedSubject) return;

  const subject = appState.selectedSubject;
  document.getElementById('chapterBreadcrumb').innerHTML = `<span>Subjects</span> / <span>${subject.name}</span> / <span>All Chapters</span>`;
  document.getElementById('chapterIcon').textContent = subject.icon || '📘';
  document.getElementById('chapterIcon').style.background = `${subject.accent_color || '#5B4CF0'}22`;
  document.getElementById('chapterTitle').textContent = `${subject.name} Chapters`;
  document.getElementById('chapterSubtitle').textContent = `All chapter data is available locally. Click any chapter to view topics and PYQs.`;
  document.getElementById('chapterInfoChips').innerHTML = `
    <div class="chip"><span class="chip-icon">📘</span>${subject.name}</div>
    <div class="chip"><span class="chip-icon">📌</span>${(subject.supported_exams || []).join(', ')}</div>
    <div class="chip"><span class="chip-icon">📚</span>${appState.chapters.length} chapters</div>
  `;
  document.getElementById('chapterPicker').innerHTML = '';
  document.getElementById('chapterTopicsList').innerHTML = appState.chapters.map((chapter, index) => `
    <div class="topic-section">
      <div class="topic-header ${appState.openCatalogChapters[chapter.id] ? 'open' : ''}" style="border-radius:${appState.openCatalogChapters[chapter.id] ? '12px 12px 0 0' : '12px'};cursor:pointer" onclick="toggleCatalogChapter(${chapter.id})">
        <div class="topic-number">${String(index + 1).padStart(2, '0')}</div>
        <div style="flex:1">
          <div class="topic-title">${chapter.title}</div>
          <div style="font-size:13px;color:var(--text-3);margin-top:4px">${chapter.resource_summary || `${chapter.topic_count || chapter.total_topics || 0} topics`}</div>
        </div>
        <div class="topic-expand">▼</div>
      </div>
      <div class="topic-body" style="display:${appState.openCatalogChapters[chapter.id] ? 'block' : 'none'};padding:0 18px 16px;background:var(--card-bg);border:1px solid var(--border);border-top:none;border-radius:0 0 12px 12px">
        ${renderCatalogEntries(chapter)}
      </div>
    </div>
  `).join('');
  document.getElementById('chapterRingText').textContent = `${subject.progress_percent || 0}%`;
  document.getElementById('chapterProgressInfo').innerHTML = `
    <div class="progress-info-title">${subject.name}</div>
    <div class="progress-info-sub">${appState.chapters.length} chapters available</div>
    <div style="margin-top:8px"><button class="btn-sm btn-sm-solid" style="font-size:11px;padding:5px 12px" onclick="openChapter(${appState.chapters[0]?.id || 1})">Open First →</button></div>
  `;
  document.getElementById('chapterProgressMeta').innerHTML = `
    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-3);margin-bottom:6px"><span>Chapters</span><span>${appState.chapters.length}</span></div>
    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-3);margin-bottom:6px"><span>Topics</span><span>${appState.chapters.reduce((sum, item) => sum + Number(item.topic_count || item.total_topics || 0), 0)}</span></div>
    <div style="display:flex;justify-content:space-between;font-size:12px;color:var(--text-3)"><span>Status</span><span>Live</span></div>
  `;
  document.getElementById('chapterExamTags').innerHTML = (subject.supported_exams || []).map((exam, index) => `
    <div class="exam-tag-detail" ${index === 0 ? 'style="color:var(--indigo-lt);border-color:rgba(79,70,229,0.3)"' : ''}>${exam}</div>
  `).join('');
  document.getElementById('chapterPyqList').innerHTML = `
    <div class="pyq-item">
      <div class="pyq-year">${subject.name}</div>
      Chapter items are loaded from local demo data.
    </div>
  `;
}

function renderCatalogEntries(chapter) {
  const entries = appState.chapterEntries[chapter.id];

  if (Array.isArray(entries) && entries.length) {
    return `
      <div style="display:flex;flex-direction:column;gap:10px;padding-top:14px">
        ${entries.map((entry, entryIndex) => `
          <div style="display:flex;flex-direction:column;gap:10px;padding:12px 14px;background:var(--navy-3);border:1px solid var(--border);border-radius:10px">
            <div style="display:flex;align-items:center;gap:14px;cursor:pointer" onclick="toggleEntryResources(${entry.id}, event)">
            <div class="topic-number" style="min-width:44px">${String(entryIndex + 1).padStart(2, '0')}</div>
            ${entry.image_url ? `
              <div style="position:relative;width:52px;height:52px;flex-shrink:0">
                <img src="${entry.image_url}" alt="${entry.title}" style="width:52px;height:52px;border-radius:8px;object-fit:cover;border:1px solid var(--border);background:var(--navy-4)">
                ${entry.entry_type === 'video' ? '<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(8,13,32,0.18);border-radius:8px"><div style="width:20px;height:20px;border-radius:50%;background:rgba(255,255,255,0.88);display:flex;align-items:center;justify-content:center;color:#111827;font-size:10px">▶</div></div>' : ''}
              </div>
            ` : ''}
            <div style="flex:1">
              <div style="font-size:14px;font-weight:600;color:var(--text-1)">${entry.title}</div>
              <div style="font-size:12px;color:var(--text-3);margin-top:4px">${entry.meta_text || 'Backend XML item'}</div>
            </div>
            <div class="subtopic-btn">${
              entry.entry_type === 'document' ? 'DOC'
              : entry.entry_type === 'video' ? 'VIDEO'
              : entry.entry_type === 'quiz' ? 'TEST'
              : entry.entry_type === 'audio' ? 'AUDIO'
              : entry.entry_type === 'flashcard' ? 'CARD'
              : 'XML'
            }</div>
            </div>
            ${renderEntryResources(entry)}
          </div>
        `).join('')}
      </div>
    `;
  }

  if (entries && entries.length === 0) {
    return `<div style="padding-top:14px;font-size:13px;color:var(--text-3)">This chapter is ready for XML wiring next. First 10 chapters are completed now.</div>`;
  }

  return `<div style="padding-top:14px"><button class="btn-sm btn-sm-solid" onclick="toggleCatalogChapter(${chapter.id}, true, event)">Load XML Items</button></div>`;
}

async function toggleCatalogChapter(chapterId, forceReload = false, event = null) {
  if (event) event.stopPropagation();

  const isOpen = Boolean(appState.openCatalogChapters[chapterId]);
  if (isOpen && !forceReload) {
    delete appState.openCatalogChapters[chapterId];
    renderChapterCatalog();
    return;
  }

  appState.openCatalogChapters[chapterId] = true;

  if (!Object.prototype.hasOwnProperty.call(appState.chapterEntries, chapterId) || forceReload) {
    appState.chapterEntries[chapterId] = [...(MOCK_DATA.entriesByChapter[chapterId] || [])];
  }

  renderChapterCatalog();
}

function renderEntryResources(entry) {
  const isOpen = Boolean(appState.openEntryCards[entry.id]);
  if (!isOpen) return '';

  const resources = appState.entryResources[entry.id] || [];
  if (!resources.length) {
    return `<div style="padding:6px 4px 2px 58px;font-size:13px;color:var(--text-3)">Preparing XML study resources...</div>`;
  }

  return `
    <div style="margin-left:58px;display:grid;gap:10px">
      ${resources.map((resource) => `
        <div style="display:grid;gap:10px;padding:12px;background:rgba(255,255,255,0.03);border:1px solid var(--border);border-radius:10px">
          <div style="display:flex;gap:12px;align-items:flex-start;cursor:pointer" onclick="openResourceDetail(${resource.id}, event)">
            ${resource.thumbnail_url ? `<img src="${resource.thumbnail_url}" alt="${resource.title}" style="width:48px;height:48px;border-radius:8px;object-fit:cover;background:var(--navy-4);border:1px solid var(--border)">` : ''}
            <div style="flex:1">
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:4px">
              <div style="font-size:14px;font-weight:600;color:var(--text-1);cursor:pointer;text-decoration:underline;text-decoration-color:rgba(129,140,248,.35)" onclick="openResourceDetail(${resource.id}, event)">${resource.title}</div>
              <span class="subtopic-btn">${
                resource.resource_type === 'document' ? 'DOC'
                : resource.resource_type === 'video' ? 'VIDEO'
                : resource.resource_type === 'quiz' ? 'TEST'
                : resource.resource_type === 'audio' ? 'AUDIO'
                : resource.resource_type === 'flashcard' ? 'CARD'
                : 'PREP'
              }</span>
            </div>
            <div style="font-size:12px;color:var(--indigo-lt);margin-bottom:4px">${resource.summary || ''}</div>
            <div style="font-size:12px;color:var(--text-3);margin-bottom:6px">${resource.meta_text || ''}</div>
            </div>
          </div>
        </div>
      `).join('')}
    </div>
  `;
}

function renderStudyResourceDetail(entryId, resource) {
  return '';
  const openKey = `${entryId}-${resource.id}`;
  if (!appState.openStudyResources[openKey]) return '';

  const notesBlock = `
    <div style="padding:14px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,0.02)">
      <div style="font-size:13px;font-weight:700;color:var(--text-1);margin-bottom:8px">Overview Notes</div>
      <div style="font-size:13px;line-height:1.7;color:var(--text-2)">${resource.content_text || 'Focused notes for quick exam revision.'}</div>
      <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
        <span class="subtopic-btn">Exam Focus</span>
        <span class="subtopic-btn">Quick Revision</span>
        <span class="subtopic-btn">${resource.meta_text || 'Study Material'}</span>
      </div>
    </div>
  `;

  const videoBlock = `
    <div style="padding:14px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,0.02)">
      <div style="font-size:13px;font-weight:700;color:var(--text-1);margin-bottom:10px">Prep Video</div>
      <div style="display:flex;gap:12px;align-items:center;padding:12px;border-radius:10px;background:var(--navy-4)">
        ${resource.thumbnail_url ? `<div style="position:relative;width:96px;height:64px;flex-shrink:0"><img src="${resource.thumbnail_url}" alt="${resource.title}" style="width:96px;height:64px;object-fit:cover;border-radius:8px"><div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div style="width:28px;height:28px;border-radius:50%;background:rgba(255,255,255,0.92);display:flex;align-items:center;justify-content:center;color:#111827;font-size:13px">▶</div></div></div>` : ''}
        <div>
          <div style="font-size:14px;font-weight:600;color:var(--text-1)">${resource.title} Lesson</div>
          <div style="font-size:12px;color:var(--text-3);margin-top:4px">${resource.meta_text || 'Video lesson'}</div>
          <div style="font-size:12px;color:var(--text-2);margin-top:8px">Concept explanation, important points, likely PYQ angle and revision strategy.</div>
        </div>
      </div>
    </div>
  `;

  const quizBlock = `
    <div style="padding:14px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,0.02)">
      <div style="font-size:13px;font-weight:700;color:var(--text-1);margin-bottom:10px">Practice Test</div>
      <div style="display:grid;gap:10px">
        <div style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--navy-4)">
          <div style="font-size:13px;color:var(--text-1);margin-bottom:6px">1. Which statement best matches ${resource.title}?</div>
          <div style="font-size:12px;color:var(--text-2)">A. Static recall only</div>
          <div style="font-size:12px;color:var(--text-2)">B. Exam-oriented concept application</div>
          <div style="font-size:12px;color:var(--text-2)">C. Unrelated current event</div>
          <div style="font-size:12px;color:var(--text-2)">D. None of the above</div>
        </div>
        <div style="padding:10px;border:1px solid var(--border);border-radius:8px;background:var(--navy-4)">
          <div style="font-size:13px;color:var(--text-1);margin-bottom:6px">2. Best way to revise this topic before exam?</div>
          <div style="font-size:12px;color:var(--text-2)">A. Skip examples</div>
          <div style="font-size:12px;color:var(--text-2)">B. Read notes + solve MCQs + revise PYQ angle</div>
          <div style="font-size:12px;color:var(--text-2)">C. Watch only one video</div>
          <div style="font-size:12px;color:var(--text-2)">D. Ignore summaries</div>
        </div>
        <div style="display:flex;gap:8px;justify-content:flex-end">
          <button class="btn-sm">Save Progress</button>
          <button class="btn-sm btn-sm-solid">Start Test</button>
        </div>
      </div>
    </div>
  `;

  const pyqBlock = `
    <div style="padding:14px;border:1px solid var(--border);border-radius:10px;background:rgba(255,255,255,0.02)">
      <div style="font-size:13px;font-weight:700;color:var(--text-1);margin-bottom:8px">PYQ / Exam Angle</div>
      <div style="font-size:13px;line-height:1.7;color:var(--text-2)">
        This topic usually appears as definition-based, comparison-based, or application-oriented questions. Focus on constitutional/legal basis, functions, limitations, and recent relevance.
      </div>
    </div>
  `;

  return `
    <div style="margin-left:60px;display:grid;gap:10px">
      ${notesBlock}
      ${(resource.resource_type === 'video' || resource.resource_type === 'document') ? videoBlock : ''}
      ${(resource.resource_type === 'quiz' || resource.resource_type === 'document' || resource.resource_type === 'flashcard') ? quizBlock : ''}
      ${pyqBlock}
    </div>
  `;
}

function toggleStudyResource(entryId, resourceId, event = null) {
  if (event) event.stopPropagation();
  const key = `${entryId}-${resourceId}`;
  if (appState.openStudyResources[key]) delete appState.openStudyResources[key];
  else appState.openStudyResources[key] = true;
  renderChapterCatalog();
}

function ensureResourcePage() {
  if (document.getElementById('screen-resource')) return;

  const style = document.createElement('style');
  style.textContent = `
    .resource-page{min-height:100vh;background:#f8fafc;color:#111827}
    .resource-shell{max-width:1180px;margin:0 auto;padding:28px 24px 48px;display:grid;grid-template-columns:minmax(0,1fr) 280px;gap:24px}
    .resource-main{background:#fff;border:1px solid #e5e7eb;border-radius:24px;padding:28px}
    .resource-aside{display:grid;gap:16px;align-content:start}
    .resource-top{display:flex;justify-content:space-between;gap:16px;align-items:flex-start;margin-bottom:20px}
    .resource-close{border:none;background:#111827;color:#fff;border-radius:10px;padding:10px 14px;cursor:pointer}
    .resource-card{border:1px solid #e5e7eb;border-radius:18px;padding:22px;background:#fff}
    .resource-card h3{font-size:28px;line-height:1.2;margin-bottom:8px}
    .resource-meta{font-size:14px;color:#64748b}
    .resource-section{border-top:1px solid #e5e7eb;padding:24px 0}
    .resource-section:first-of-type{border-top:none}
    .resource-section h4{font-size:19px;margin-bottom:10px;color:#0f172a}
    .resource-section p{font-size:15px;line-height:1.9;color:#334155}
    .resource-section ul{margin-top:12px;padding-left:20px;color:#334155;line-height:1.9}
    .resource-banner{width:100%;max-height:320px;object-fit:cover;border-radius:16px;border:1px solid #e5e7eb;margin-top:14px}
    .resource-actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
    .resource-pill{background:#eff6ff;color:#1d4ed8;border-radius:999px;padding:8px 12px;font-size:13px;font-weight:600}
    .resource-sidecard{background:#fff;border:1px solid #e5e7eb;border-radius:18px;padding:18px}
    .resource-sidecard h5{font-size:15px;margin-bottom:10px;color:#111827}
    .resource-sidecard p,.resource-sidecard li{font-size:13px;color:#475569;line-height:1.7}
    .resource-sidecard ul{padding-left:18px}
    @media (max-width: 980px){
      .resource-shell{grid-template-columns:1fr}
    }
  `;
  document.head.appendChild(style);

  const screen = document.createElement('div');
  screen.id = 'screen-resource';
  screen.className = 'screen';
  screen.innerHTML = `
    <div class="resource-page">
      <div class="resource-shell">
        <div class="resource-main">
          <div class="resource-top">
            <div>
              <div style="font-size:12px;font-weight:700;color:#4f46e5;letter-spacing:.08em;text-transform:uppercase">Study Resource</div>
              <div id="resourceDetailHeader"></div>
            </div>
            <button class="resource-close" onclick="closeResourceDetail()">Back</button>
          </div>
          <div id="resourceDetailBody"></div>
        </div>
        <aside class="resource-aside" id="resourceDetailAside"></aside>
      </div>
    </div>
  `;
  document.body.appendChild(screen);
}

function closeResourceDetail() {
  const target = appState.resourceBackScreen || 'chapter';
  switchScreen(target);
  activateScreenButton(target === 'chapter' ? 'Chapter Detail' : 'Subjects');
}

function renderResourceDetail() {
  ensureResourcePage();
  const detail = appState.activeResourceDetail;
  if (!detail || !detail.resource) return;

  document.getElementById('resourceDetailHeader').innerHTML = `
    <h2 style="font-size:30px;line-height:1.25;color:#111827;margin:8px 0">${detail.resource.title}</h2>
    <div class="resource-meta">${detail.resource.summary || ''} · ${detail.resource.meta_text || ''}</div>
  `;

  document.getElementById('resourceDetailBody').innerHTML = `
    <div class="resource-card">
      <h3>${detail.resource.title}</h3>
      <div class="resource-meta">${detail.resource.summary || ''}</div>
      <div class="resource-actions">
        <span class="resource-pill">${detail.resource.resource_type || 'study'}</span>
        <span class="resource-pill">${detail.resource.meta_text || 'Exam preparation'}</span>
      </div>
      ${detail.resource.thumbnail_url ? `<img class="resource-banner" src="${detail.resource.thumbnail_url}" alt="${detail.resource.title}">` : ''}
    </div>
    ${detail.article_html ? detail.article_html : detail.sections.map((section) => `
      <section class="resource-section">
        <h4>${section.heading}</h4>
        <p>${section.body}</p>
        ${section.image_url ? `<img class="resource-banner" src="${section.image_url}" alt="${section.heading}">` : ''}
        ${section.bullets && section.bullets.length ? `<ul>${section.bullets.map((item) => `<li>${item}</li>`).join('')}</ul>` : ''}
      </section>
    `).join('')}
  `;

  document.getElementById('resourceDetailAside').innerHTML = detail.aside_html || `
    <div class="resource-sidecard">
      <h5>Resource Info</h5>
      <p>${detail.resource.summary || 'Study material'}</p>
      <p style="margin-top:8px">${detail.resource.meta_text || 'Exam preparation content'}</p>
    </div>
    <div class="resource-sidecard">
      <h5>How To Use</h5>
      <ul>
        <li>Read the overview first.</li>
        <li>Revise section-wise bullets.</li>
        <li>Go back and open test/video resources next.</li>
      </ul>
    </div>
    <div class="resource-sidecard">
      <h5>Quick Action</h5>
      <p>After reading this page, return to chapter detail and continue with tests, videos, and revision cards.</p>
    </div>
  `;

  switchScreen('resource');
}

async function openResourceDetail(resourceId, event = null) {
  if (event) event.stopPropagation();
  const parsed = MOCK_DATA.resourceDetailById[resourceId] || null;
  if (!parsed || !parsed.resource) {
    throw new Error('Resource detail is empty');
  }
  appState.activeResourceDetail = parsed;
  appState.resourceBackScreen = 'chapter';
  renderResourceDetail();
}

async function toggleEntryResources(entryId, event = null) {
  if (event) event.stopPropagation();

  if (appState.openEntryCards[entryId]) {
    delete appState.openEntryCards[entryId];
    renderChapterCatalog();
    return;
  }

  appState.openEntryCards[entryId] = true;
  if (!appState.entryResources[entryId]) {
    appState.entryResources[entryId] = [...(MOCK_DATA.resourcesByEntry[entryId] || [])];
  }
  renderChapterCatalog();
}

async function loadSubjects() {
  const search = appState.search.trim().toLowerCase();
  appState.subjects = MOCK_DATA.subjects
    .filter((subject) => {
      if (!appState.exam) return true;
      const target = String(appState.exam).toLowerCase();
      return (subject.supported_exams || []).some((exam) => String(exam).toLowerCase().includes(target));
    })
    .filter((subject) => !search || subject.name.toLowerCase().includes(search))
    .filter((subject) => {
      if (appState.status === 'bookmarked') return Boolean(subject.is_bookmarked);
      if (appState.status === 'completed') return Number(subject.progress_percent) >= 100;
      if (appState.status === 'in_progress') return Number(subject.progress_percent) > 0 && Number(subject.progress_percent) < 100;
      if (appState.status === 'not_started') return Number(subject.progress_percent) === 0;
      return true;
    });
  renderSubjects();
}

async function openSubject(subjectId) {
  const subject = appState.subjects.find(item => Number(item.id) === Number(subjectId));
  if (!subject) return;
  appState.selectedSubject = subject;
  appState.chapters = [...(MOCK_DATA.chaptersBySubject[subjectId] || [])];
  appState.selectedChapter = null;
  appState.chapterEntries = {};
  appState.openCatalogChapters = {};
  appState.entryResources = {};
  appState.openEntryCards = {};
  appState.openStudyResources = {};
  renderChapterCatalog();
  switchScreen('chapter');
  activateScreenButton('Chapter Detail');
}

async function openChapter(chapterId, switchView = true) {
  appState.selectedChapter = appState.chapters.find(item => Number(item.id) === Number(chapterId)) || null;
  appState.topics = [...(MOCK_DATA.topicsByChapter[chapterId] || [])];
  appState.questions = [...(MOCK_DATA.questionsByChapter[chapterId] || [])];
  renderChapter();
  if (switchView) {
    switchScreen('chapter');
    activateScreenButton('Chapter Detail');
  }
}

function setupSubjectsPage() {
  document.getElementById('subjectSearch').addEventListener('input', async function() {
    appState.search = this.value.trim();
    await loadSubjects();
  });

  document.getElementById('examFilter').addEventListener('change', async function() {
    appState.exam = this.value;
    await loadSubjects();
  });

  document.querySelectorAll('.filter-tab').forEach(button => {
    button.addEventListener('click', async function() {
      document.querySelectorAll('.filter-tab').forEach(item => item.classList.remove('active'));
      this.classList.add('active');
      appState.status = this.dataset.status || '';
      await loadSubjects();
    });
  });
}

function ensureAuthModal() {
  if (document.getElementById('authModal')) return;

  const style = document.createElement('style');
  style.textContent = `
    .auth-overlay{position:fixed;inset:0;background:rgba(2,6,23,.7);backdrop-filter:blur(2px);display:none;align-items:center;justify-content:center;z-index:2000;padding:16px}
    .auth-overlay.open{display:flex}
    .auth-card{width:min(420px,100%);background:#0f172a;border:1px solid rgba(148,163,184,.28);border-radius:16px;padding:20px}
    .auth-tabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:14px}
    .auth-tab{border:1px solid rgba(148,163,184,.28);background:transparent;color:#cbd5e1;border-radius:10px;padding:9px 10px;cursor:pointer;font-size:13px;font-weight:600}
    .auth-tab.active{background:#4f46e5;border-color:#4f46e5;color:#fff}
    .auth-title{font-size:20px;font-weight:800;color:#f8fafc;margin-bottom:6px}
    .auth-sub{font-size:13px;color:#94a3b8;margin-bottom:14px}
    .auth-field{display:grid;gap:6px;margin-bottom:10px}
    .auth-field label{font-size:12px;font-weight:600;color:#cbd5e1}
    .auth-field input{height:40px;border-radius:10px;border:1px solid rgba(148,163,184,.28);background:#020617;color:#f8fafc;padding:0 12px;outline:none}
    .auth-actions{display:flex;justify-content:flex-end;gap:10px;margin-top:14px}
    .auth-btn{border-radius:10px;border:none;padding:10px 14px;cursor:pointer;font-weight:700;font-size:13px}
    .auth-cancel{background:#1e293b;color:#cbd5e1}
    .auth-submit{background:#4f46e5;color:#fff}
  `;
  document.head.appendChild(style);

  const modal = document.createElement('div');
  modal.id = 'authModal';
  modal.className = 'auth-overlay';
  modal.innerHTML = `
    <div class="auth-card" role="dialog" aria-modal="true" aria-label="Authentication">
      <div class="auth-tabs">
        <button class="auth-tab active" data-auth-mode="login">Sign in</button>
        <button class="auth-tab" data-auth-mode="trial">Sign up</button>
      </div>
      <div class="auth-title" id="authTitle">Welcome Back</div>
      <div class="auth-sub" id="authSub">Log in to continue your preparation.</div>
      <form id="authForm">
        <div class="auth-field">
          <label>Email</label>
          <input type="email" id="authEmail" placeholder="you@example.com" required />
        </div>
        <div class="auth-field">
          <label id="authPasswordLabel">Password</label>
          <input type="password" id="authPassword" placeholder="Enter password" required />
        </div>
        <div class="auth-actions">
          <button type="button" class="auth-btn auth-cancel" id="authCancel">Cancel</button>
          <button type="submit" class="auth-btn auth-submit" id="authSubmit">Log in</button>
        </div>
      </form>
      <div style="margin-top:10px;text-align:center;font-size:12px;color:#94a3b8">
        <span id="authSwitchText">New here?</span>
        <button type="button" id="authSwitchBtn" style="background:none;border:none;color:#818cf8;cursor:pointer;font-weight:700;padding:0 0 0 4px">Create account</button>
      </div>
    </div>
  `;
  document.body.appendChild(modal);

  modal.addEventListener('click', (event) => {
    if (event.target === modal) closeAuthModal();
  });
  document.getElementById('authCancel').addEventListener('click', closeAuthModal);
  bindAuthModalEvents();
}

function bindAuthModalEvents() {
  const tabs = Array.from(document.querySelectorAll('.auth-tab'));
  tabs.forEach((tab) => {
    tab.addEventListener('click', () => setAuthMode(tab.dataset.authMode || 'login'));
  });

  document.getElementById('authForm').addEventListener('submit', (event) => {
    event.preventDefault();
    const modal = document.getElementById('authModal');
    const mode = modal?.dataset.mode || 'login';

    closeAuthModal();
    if (mode === 'trial') {
      switchScreen('subjects');
      return;
    }
    switchScreen('dashboard');
  });

  document.getElementById('authSwitchBtn').addEventListener('click', () => {
    const modal = document.getElementById('authModal');
    const mode = modal?.dataset.mode === 'trial' ? 'login' : 'trial';
    setAuthMode(mode);
  });
}

function setAuthMode(mode) {
  const isTrial = mode === 'trial';
  const modal = document.getElementById('authModal');
  if (!modal) return;

  modal.dataset.mode = mode;
  document.getElementById('authTitle').textContent = isTrial ? 'Create Account' : 'Welcome Back';
  document.getElementById('authSub').textContent = isTrial
    ? 'Sign up and start learning now.'
    : 'Sign in to continue your preparation.';
  document.getElementById('authPasswordLabel').textContent = isTrial ? 'Create Password' : 'Password';
  document.getElementById('authPassword').placeholder = isTrial ? 'Create password' : 'Enter password';
  document.getElementById('authSubmit').textContent = isTrial ? 'Sign up' : 'Sign in';
  document.getElementById('authSwitchText').textContent = isTrial ? 'Already have an account?' : 'New here?';
  document.getElementById('authSwitchBtn').textContent = isTrial ? 'Sign in' : 'Create account';

  document.querySelectorAll('.auth-tab').forEach((tab) => {
    tab.classList.toggle('active', tab.dataset.authMode === mode);
  });
}

function openAuthModal(mode = 'login') {
  ensureAuthModal();
  setAuthMode(mode);
  const modal = document.getElementById('authModal');
  if (!modal) return;
  modal.classList.add('open');
  document.getElementById('authEmail').focus();
}

function closeAuthModal() {
  const modal = document.getElementById('authModal');
  if (!modal) return;
  modal.classList.remove('open');
}

function setupLandingNav() {
  const landingScreen = document.getElementById('screen-landing');
  if (!landingScreen) return;

  const navLinks = Array.from(landingScreen.querySelectorAll('.nav-links a[data-scroll-target]'));
  const stickyOffset = 84;

  navLinks.forEach((link) => {
    link.addEventListener('click', (event) => {
      event.preventDefault();
      const targetId = link.getAttribute('data-scroll-target');

      if (targetId === 'test-series-section') {
        switchScreen('quiz');
        return;
      }

      if (targetId === 'current-affairs-section') {
        switchScreen('dashboard');
        return;
      }

      if (targetId === 'subjects-section') {
        switchScreen('subjects');
        return;
      }

      switchScreen('landing');
      const target = targetId ? document.getElementById(targetId) : null;
      if (!target) return;

      const top = window.scrollY + target.getBoundingClientRect().top - stickyOffset;
      window.scrollTo({ top: Math.max(top, 0), behavior: 'smooth' });

      navLinks.forEach((item) => item.classList.remove('active'));
      link.classList.add('active');
    });
  });

  const loginBtn = landingScreen.querySelector('.nav-right .btn-ghost');
  if (loginBtn) {
    loginBtn.addEventListener('click', () => {
      openAuthModal('login');
    });
  }

  const startBtn = landingScreen.querySelector('.nav-right .btn-primary');
  if (startBtn) {
    startBtn.addEventListener('click', () => {
      openAuthModal('trial');
    });
  }

  const heroStartBtn = landingScreen.querySelector('.btn-hero-primary');
  if (heroStartBtn) {
    heroStartBtn.addEventListener('click', () => {
      openAuthModal('trial');
    });
  }

  const demoBtn = landingScreen.querySelector('.btn-hero-outline');
  if (demoBtn) {
    demoBtn.addEventListener('click', () => {
      switchScreen('quiz');
    });
  }

  const ctaBtn = landingScreen.querySelector('.btn-cta');
  if (ctaBtn) {
    ctaBtn.addEventListener('click', () => {
      openAuthModal('trial');
    });
  }
}

function setupLandingSectionObserver() {
  const landingScreen = document.getElementById('screen-landing');
  if (!landingScreen) return;

  const navLinks = Array.from(landingScreen.querySelectorAll('.nav-links a[data-scroll-target]'));
  const targets = navLinks
    .map((link) => document.getElementById(link.getAttribute('data-scroll-target') || ''))
    .filter(Boolean);

  if (!targets.length) return;

  const observer = new IntersectionObserver(
    (entries) => {
      const visible = entries
        .filter((entry) => entry.isIntersecting)
        .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];

      if (!visible) return;
      navLinks.forEach((link) => {
        link.classList.toggle('active', link.getAttribute('data-scroll-target') === visible.target.id);
      });
    },
    { rootMargin: '-35% 0px -55% 0px', threshold: [0.2, 0.35, 0.5] }
  );

  targets.forEach((target) => observer.observe(target));
}

function setupGlobalScreenNav() {
  document.addEventListener('click', (event) => {
    const link = event.target.closest('.nav-links a[data-screen-target]');
    if (!link) return;

    event.preventDefault();
    const screenId = link.getAttribute('data-screen-target');
    if (!screenId) return;

    switchScreen(screenId);

    const navWrap = link.closest('.nav-links');
    if (!navWrap) return;
    navWrap.querySelectorAll('a').forEach((item) => item.classList.remove('active'));
    link.classList.add('active');
  });
}

bindQuizOptions();
setupLandingNav();
setupLandingSectionObserver();
setupGlobalScreenNav();
setupSubjectsPage();
bindTopicAccordion();
ensureResourcePage();
loadSubjects().catch(console.error);
