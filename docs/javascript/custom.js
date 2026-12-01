// Custom JavaScript for Research Data and Methods Workshop Series

document.addEventListener('DOMContentLoaded', function() {
    // Smooth scrolling for in-page anchor links
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = targetId ? document.getElementById(targetId) : null;

            if (targetElement) {
                e.preventDefault();
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    renderHomepageSessions();
});

function toggleWorkshopDetails(workshopId) {
    const details = document.getElementById(workshopId);
    if (details) {
        details.classList.toggle('hidden');
    }
}

function escapeHtml(text) {
    return String(text ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

function toSiteUrl(docPath) {
    if (!docPath) {
        return '#';
    }

    if (/^(https?:)?\/\//.test(docPath) || docPath.startsWith('#') || docPath.startsWith('/')) {
        return docPath;
    }

    if (docPath.endsWith('index.md')) {
        return docPath.slice(0, -'index.md'.length);
    }

    if (docPath.endsWith('.md')) {
        return docPath.slice(0, -'.md'.length) + '/';
    }

    return docPath;
}

function getCologneTodayUtc() {
    const cologneTimeZone = 'Europe/Berlin';
    const cologneTodayParts = new Intl.DateTimeFormat('en-CA', {
        timeZone: cologneTimeZone,
        year: 'numeric',
        month: '2-digit',
        day: '2-digit'
    }).formatToParts(new Date());

    const todayYear = Number(cologneTodayParts.find(part => part.type === 'year')?.value);
    const todayMonth = Number(cologneTodayParts.find(part => part.type === 'month')?.value);
    const todayDay = Number(cologneTodayParts.find(part => part.type === 'day')?.value);

    return Date.UTC(todayYear, todayMonth - 1, todayDay);
}

function formatSessionDate(utcDate) {
    return new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Europe/Berlin',
        day: 'numeric',
        month: 'long',
        year: 'numeric'
    }).format(new Date(utcDate));
}

function getCalendarUrlForSeries(series, explicitCalendarUrl) {
    if (explicitCalendarUrl) {
        return toSiteUrl(explicitCalendarUrl);
    }

    const calendarBySeries = {
        'Winter 2026-27 Workshops': 'agenda/winter-2026-27.ics',
        'Summer 2026 Workshops': 'agenda/summer-2026.ics',
        'Winter 2025-26 Workshops': 'agenda/winter-2025-26.ics'
    };

    return toSiteUrl(calendarBySeries[series] || 'workshops/index.md');
}

function renderSessionActions(primaryUrl, series, explicitCalendarUrl) {
    const calendarUrl = getCalendarUrlForSeries(series, explicitCalendarUrl);

    return `
        <div class="next-session-actions">
            <a class="btn-primary next-session-primary-action" href="${escapeHtml(primaryUrl)}">Open Session</a>
            <a class="btn-secondary" href="${escapeHtml(calendarUrl)}">Subscribe to Calendar</a>
            <a class="btn-secondary" href="${escapeHtml(toSiteUrl('workshops/index.md'))}">Browse Workshops</a>
            <a class="btn-secondary" href="https://matrix.to/#/#sfb1252-talks:uni.koeln.de">Join Matrix</a>
        </div>
    `;
}

async function parseSchedule(schedulePath, seriesName) {
    const response = await fetch(toSiteUrl(schedulePath));

    if (!response.ok) {
        throw new Error(`Schedule request failed: ${response.status}`);
    }

    const scheduleDocument = new DOMParser().parseFromString(await response.text(), 'text/html');
    const scheduleUrl = new URL(toSiteUrl(schedulePath), window.location.href).href;
    const monthNumbers = {
        January: 1,
        February: 2,
        March: 3,
        April: 4,
        May: 5,
        June: 6,
        July: 7,
        August: 8,
        September: 9,
        October: 10,
        November: 11,
        December: 12
    };

    return Array.from(scheduleDocument.querySelectorAll('h3'))
        .map(heading => {
            const headingMatch = heading.textContent.trim().match(/^(\d+)\.\s*(.+)$/);
            const details = [];
            let sibling = heading.nextElementSibling;

            while (sibling && sibling.tagName !== 'H3') {
                details.push(sibling.textContent.trim());
                sibling = sibling.nextElementSibling;
            }

            if (!headingMatch) {
                return null;
            }

            const dateMatch = details.join(' ').match(/Date:\s*(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})/);
            const speakerMatch = details.join(' ').match(/Speaker(?:s)?:\s*([^\n]+?)(?=\s+Focus:|$)/);

            if (!dateMatch || !monthNumbers[dateMatch[2]]) {
                return null;
            }

            const sessionLink = heading.querySelector('a');
            return {
                number: Number(headingMatch[1]),
                series: seriesName,
                title: headingMatch[2],
                summary: details.join(' ').match(/Focus:\s*(.+)$/)?.[1] || '',
                speaker: speakerMatch?.[1]?.trim() || 'TBC',
                url: sessionLink
                    ? new URL(sessionLink.getAttribute('href'), response.url).href
                    : scheduleUrl,
                cancelled: false,
                utcDate: Date.UTC(Number(dateMatch[3]), monthNumbers[dateMatch[2]] - 1, Number(dateMatch[1]))
            };
        })
        .filter(Boolean);
}

function renderNextSessionCard(card, sessions, explicitCalendarUrl) {
    const todayUtc = getCologneTodayUtc();
    const upcomingSessions = sessions
        .filter(session => !session.cancelled && session.utcDate >= todayUtc)
        .sort((a, b) => a.utcDate - b.utcDate);

    if (!upcomingSessions.length) {
        card.innerHTML = `
            <p class="next-session-label">Next upcoming session</p>
            <p class="next-session-title">No upcoming session is currently listed.</p>
            <p class="next-session-meta">See the schedule for future updates.</p>
            ${renderSessionActions(toSiteUrl('workshops/index.md'), '', explicitCalendarUrl)}
        `;
        return;
    }

    const next = upcomingSessions[0];
    const days = Math.round((next.utcDate - todayUtc) / (1000 * 60 * 60 * 24));
    const formattedDate = formatSessionDate(next.utcDate);

    card.innerHTML = `
        <p class="next-session-label">Next upcoming session</p>
        <p class="next-session-title"><a href="${escapeHtml(next.url)}">${escapeHtml(next.title)}</a></p>
        <p class="next-session-meta">${escapeHtml(formattedDate)}</p>
        <p class="next-session-countdown">${days === 0 ? 'Today' : `${days} day${days === 1 ? '' : 's'} to go`}</p>
        ${renderSessionActions(next.url, next.series, explicitCalendarUrl)}
    `;
}

async function renderHomepageSessions() {
    const card = document.getElementById('next-session-card');
    if (!card) {
        return;
    }

    const schedulePath = card.dataset.scheduleUrl || 'agenda/winter-2026-27-schedule.md';
    const seriesName = card.dataset.series || 'Winter 2026-27 Workshops';
    const calendarUrl = card.dataset.calendarUrl || '';

    try {
        const sessions = await parseSchedule(schedulePath, seriesName);
        renderNextSessionCard(card, sessions, calendarUrl);
    } catch (error) {
        console.error('Could not load the active schedule:', error);
        card.innerHTML = `
            <p class="next-session-label">Next upcoming session</p>
            <p class="next-session-meta">The schedule is temporarily unavailable.</p>
            <a class="btn-secondary" href="${escapeHtml(toSiteUrl(schedulePath))}">Open Schedule</a>
        `;
    }
}
