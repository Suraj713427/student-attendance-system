/**
 * Student Attendance System - Dashboard JavaScript
 * Handles all frontend interactions and data visualization
 */

// Global variables
let attendanceChart = null;
let studentChart = null;
let currentSection = 'dashboard';

// Initialize the dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Initializing Student Attendance Dashboard');
    
    // Initialize navigation
    initializeNavigation();
    
    // Initialize camera controls
    initializeCameraControls();
    
    // Load initial data
    loadSystemInfo();
    loadDashboardData();
    loadAttendanceDates();
    loadStudentList();
    
    // Set up auto-refresh
    setInterval(refreshDashboard, 30000); // Refresh every 30 seconds
});

/**
 * Navigation Management
 */
function initializeNavigation() {
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Remove active class from all links
            navLinks.forEach(l => l.classList.remove('active'));
            
            // Add active class to clicked link
            this.classList.add('active');
            
            // Get target section
            const targetSection = this.getAttribute('href').substring(1);
            showSection(targetSection);
        });
    });
}

function showSection(sectionId) {
    // Hide all sections
    const sections = document.querySelectorAll('.content-section');
    sections.forEach(section => {
        section.style.display = 'none';
    });
    
    // Show target section
    const targetSection = document.getElementById(sectionId);
    if (targetSection) {
        targetSection.style.display = 'block';
        targetSection.classList.add('fade-in');
        currentSection = sectionId;
        
        // Load section-specific data
        loadSectionData(sectionId);
    }
}

function loadSectionData(sectionId) {
    switch(sectionId) {
        case 'dashboard':
            loadDashboardData();
            break;
        case 'attendance':
            loadAttendanceData();
            break;
        case 'students':
            loadStudentStats();
            break;
        case 'gallery':
            loadGalleryData();
            break;
    }
}

/**
 * System Information
 */
async function loadSystemInfo() {
    try {
        const response = await fetch('/api/system/info');
        const data = await response.json();
        
        const statusElement = document.getElementById('systemStatus');
        statusElement.innerHTML = `
            System loaded successfully - ${data.total_known_students} students registered, 
            ${data.total_attendance_days} days of data available
        `;
        
        // Update system alert class based on status
        const alertElement = document.getElementById('systemAlert');
        alertElement.className = 'alert alert-success alert-dismissible fade show';
        
    } catch (error) {
        console.error('Error loading system info:', error);
        const statusElement = document.getElementById('systemStatus');
        statusElement.textContent = 'System error - Please check console for details';
        
        const alertElement = document.getElementById('systemAlert');
        alertElement.className = 'alert alert-danger alert-dismissible fade show';
    }
}

/**
 * Dashboard Data Loading
 */
async function loadDashboardData() {
    try {
        // Load multiple data sources in parallel
        const [systemInfo, todayAttendance, cameraStatus, studentStats] = await Promise.all([
            fetch('/api/system/info').then(r => r.json()),
            fetch('/api/attendance').then(r => r.json()),
            fetch('/api/camera/status').then(r => r.json()),
            fetch('/api/students/stats').then(r => r.json())
        ]);
        
        // Update dashboard cards
        updateDashboardCards(systemInfo, todayAttendance, cameraStatus);
        
        // Update charts
        updateAttendanceChart(studentStats.stats);
        updateStudentChart(studentStats.stats);
        
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        showError('Failed to load dashboard data');
    }
}

function updateDashboardCards(systemInfo, attendanceData, cameraStatus) {
    // Total Students
    document.getElementById('totalStudents').textContent = systemInfo.total_known_students;
    
    // Today's Attendance
    document.getElementById('todayAttendance').textContent = attendanceData.attendance.length;
    
    // Total Days
    document.getElementById('totalDays').textContent = systemInfo.total_attendance_days;
    
    // Camera Status
    const cameraElement = document.getElementById('cameraStatus');
    if (cameraStatus.active) {
        cameraElement.innerHTML = '<i class="fas fa-circle text-success me-1"></i>Active';
    } else {
        cameraElement.innerHTML = '<i class="fas fa-circle text-danger me-1"></i>Inactive';
    }
}

/**
 * Chart Management
 */
function updateAttendanceChart(studentStats) {
    const ctx = document.getElementById('attendanceChart').getContext('2d');
    
    if (attendanceChart) {
        attendanceChart.destroy();
    }
    
    // Prepare data for the last 7 days
    const labels = [];
    const data = [];
    
    for (let i = 6; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        labels.push(date.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }));
        
        // Count students present on this date
        const dateStr = date.toISOString().split('T')[0];
        const presentCount = studentStats.filter(student => 
            student.dates_present.includes(dateStr)
        ).length;
        
        data.push(presentCount);
    }
    
    attendanceChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Students Present',
                data: data,
                borderColor: '#4e73df',
                backgroundColor: 'rgba(78, 115, 223, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.3
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    grid: {
                        display: false
                    }
                },
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            }
        }
    });
}

function updateStudentChart(studentStats) {
    const ctx = document.getElementById('studentChart').getContext('2d');
    
    if (studentChart) {
        studentChart.destroy();
    }
    
    // Calculate attendance ranges
    const ranges = {
        'High (15+ days)': 0,
        'Medium (5-14 days)': 0,
        'Low (1-4 days)': 0,
        'No attendance': 0
    };
    
    studentStats.forEach(student => {
        if (student.total_days >= 15) {
            ranges['High (15+ days)']++;
        } else if (student.total_days >= 5) {
            ranges['Medium (5-14 days)']++;
        } else if (student.total_days >= 1) {
            ranges['Low (1-4 days)']++;
        } else {
            ranges['No attendance']++;
        }
    });
    
    studentChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: Object.keys(ranges),
            datasets: [{
                data: Object.values(ranges),
                backgroundColor: [
                    '#1cc88a',
                    '#36b9cc',
                    '#f6c23e',
                    '#e74a3b'
                ],
                hoverBackgroundColor: [
                    '#17a673',
                    '#2c9faf',
                    '#dda20a',
                    '#c0392b'
                ],
                borderWidth: 2,
                borderColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 20,
                        usePointStyle: true
                    }
                }
            }
        }
    });
}

/**
 * Attendance Management
 */
async function loadAttendanceDates() {
    try {
        const response = await fetch('/api/attendance/dates');
        const data = await response.json();
        
        const selector = document.getElementById('dateSelector');
        selector.innerHTML = '<option value="">Select a date...</option>';
        
        data.dates.forEach(date => {
            const option = document.createElement('option');
            option.value = date;
            option.textContent = formatDate(date);
            selector.appendChild(option);
        });
        
        // Select today's date if available
        const today = new Date().toISOString().split('T')[0];
        if (data.dates.includes(today)) {
            selector.value = today;
            loadAttendanceData(today);
        } else if (data.dates.length > 0) {
            selector.value = data.dates[0];
            loadAttendanceData(data.dates[0]);
        }
        
        // Add event listener
        selector.addEventListener('change', function() {
            loadAttendanceData(this.value);
        });
        
    } catch (error) {
        console.error('Error loading attendance dates:', error);
    }
}

async function loadAttendanceData(date = null) {
    const selectedDate = date || document.getElementById('dateSelector').value;
    
    if (!selectedDate) {
        document.getElementById('attendanceTableBody').innerHTML = 
            '<tr><td colspan="4" class="text-center text-muted">Please select a date</td></tr>';
        return;
    }
    
    try {
        const response = await fetch(`/api/attendance?date=${selectedDate}`);
        const data = await response.json();
        
        const tbody = document.getElementById('attendanceTableBody');
        
        if (data.attendance.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" class="text-center text-muted">No attendance records for this date</td></tr>';
            return;
        }
        
        tbody.innerHTML = data.attendance.map((record, index) => `
            <tr>
                <td>${index + 1}</td>
                <td>
                    <strong>${record.Name}</strong>
                </td>
                <td>
                    <i class="fas fa-clock me-1"></i>
                    ${record.Time}
                </td>
                <td>
                    <span class="status-present">
                        <i class="fas fa-check me-1"></i>Present
                    </span>
                </td>
            </tr>
        `).join('');
        
    } catch (error) {
        console.error('Error loading attendance data:', error);
        document.getElementById('attendanceTableBody').innerHTML = 
            '<tr><td colspan="4" class="text-center text-danger">Error loading attendance data</td></tr>';
    }
}

function refreshAttendance() {
    loadAttendanceData();
}

/**
 * Student Statistics
 */
async function loadStudentStats() {
    try {
        const response = await fetch('/api/students/stats');
        const data = await response.json();
        
        const container = document.getElementById('studentStats');
        
        if (data.stats.length === 0) {
            container.innerHTML = '<div class="col-12 text-center text-muted">No student data available</div>';
            return;
        }
        
        container.innerHTML = data.stats.map(student => `
            <div class="col-lg-4 col-md-6 mb-4">
                <div class="student-card">
                    <h5>
                        <i class="fas fa-user-graduate me-2"></i>
                        ${student.name}
                    </h5>
                    <div class="d-flex justify-content-between align-items-center">
                        <span class="badge bg-light text-dark">
                            ${student.total_days} days present
                        </span>
                        <div>
                            <button class="btn btn-sm btn-outline-light" onclick="viewStudentImages('${student.name}')">
                                <i class="fas fa-images me-1"></i>View Images
                            </button>
                        </div>
                    </div>
                    <div class="mt-2">
                        <small>Last seen: ${student.dates_present.length > 0 ? formatDate(student.dates_present[student.dates_present.length - 1]) : 'Never'}</small>
                    </div>
                </div>
            </div>
        `).join('');
        
    } catch (error) {
        console.error('Error loading student stats:', error);
        document.getElementById('studentStats').innerHTML = 
            '<div class="col-12 text-center text-danger">Error loading student statistics</div>';
    }
}

function viewStudentImages(studentName) {
    // Switch to gallery section and load student images
    showSection('gallery');
    document.getElementById('studentImageSelector').value = studentName;
    loadRecognizedImages(studentName);
}

/**
 * Gallery Management
 */
async function loadStudentList() {
    try {
        const response = await fetch('/api/students');
        const data = await response.json();
        
        const selector = document.getElementById('studentImageSelector');
        if (!selector) return;
        
        selector.innerHTML = '<option value="">Select a student...</option>';
        
        data.students.forEach(student => {
            const option = document.createElement('option');
            option.value = student;
            option.textContent = student;
            selector.appendChild(option);
        });
        
        selector.addEventListener('change', function() {
            if (this.value) {
                loadRecognizedImages(this.value);
            } else {
                document.getElementById('recognizedGallery').innerHTML = 
                    '<div class="col-12 text-center"><p class="text-muted">Select a student to view their recognized images</p></div>';
            }
        });
        
    } catch (error) {
        console.error('Error loading student list:', error);
    }
}

async function loadGalleryData() {
    loadUnknownImages();
}

async function loadRecognizedImages(studentName) {
    try {
        const response = await fetch(`/api/images/recognized/${studentName}`);
        const data = await response.json();
        
        const gallery = document.getElementById('recognizedGallery');
        
        if (data.images.length === 0) {
            gallery.innerHTML = '<div class="col-12 text-center text-muted">No images found for this student</div>';
            return;
        }
        
        gallery.innerHTML = '<div class="image-grid">' + 
            data.images.map(image => `
                <div class="image-item">
                    <img src="${image.path}" 
                         class="img-fluid gallery-image" 
                         alt="${studentName}"
                         onclick="showImageModal('${image.path}', '${studentName}', '${image.timestamp}')">
                    <div class="image-overlay">
                        <small>${image.timestamp}</small>
                    </div>
                </div>
            `).join('') + '</div>';
        
    } catch (error) {
        console.error('Error loading recognized images:', error);
        document.getElementById('recognizedGallery').innerHTML = 
            '<div class="col-12 text-center text-danger">Error loading images</div>';
    }
}

async function loadUnknownImages() {
    try {
        const response = await fetch('/api/images/unknown');
        const data = await response.json();
        
        const gallery = document.getElementById('unknownGallery');
        
        if (data.images.length === 0) {
            gallery.innerHTML = '<div class="text-center text-muted">No unknown faces detected</div>';
            return;
        }
        
        gallery.innerHTML = '<div class="image-grid">' + 
            data.images.slice(0, 10).map(image => `
                <div class="image-item">
                    <img src="${image.path}" 
                         class="img-fluid gallery-image" 
                         alt="Unknown"
                         onclick="showImageModal('${image.path}', 'Unknown Person', '${image.timestamp}')">
                    <div class="image-overlay">
                        <small>${image.timestamp}</small>
                    </div>
                </div>
            `).join('') + '</div>';
        
        if (data.images.length > 10) {
            gallery.innerHTML += `<div class="text-center mt-3">
                <small class="text-muted">Showing 10 of ${data.images.length} unknown faces</small>
            </div>`;
        }
        
    } catch (error) {
        console.error('Error loading unknown images:', error);
        document.getElementById('unknownGallery').innerHTML = 
            '<div class="text-center text-danger">Error loading unknown images</div>';
    }
}

function showImageModal(imagePath, title, timestamp) {
    document.getElementById('modalImage').src = imagePath;
    document.getElementById('imageModalTitle').textContent = title;
    document.getElementById('imageTimestamp').textContent = `Captured: ${timestamp}`;
    
    const modal = new bootstrap.Modal(document.getElementById('imageModal'));
    modal.show();
}

/**
 * Utility Functions
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    });
}

function showError(message) {
    console.error(message);
    // You could implement a toast notification system here
}

function refreshDashboard() {
    if (currentSection === 'dashboard') {
        loadDashboardData();
    }
}

/**
 * Camera Controls
 */
function initializeCameraControls() {
    const startBtn = document.getElementById('startCameraBtn');
    const stopBtn = document.getElementById('stopCameraBtn');
    
    if (startBtn && stopBtn) {
        startBtn.addEventListener('click', startCamera);
        stopBtn.addEventListener('click', stopCamera);
        
        // Check initial camera status
        checkCameraStatus();
    }
}

async function startCamera() {
    try {
        const startBtn = document.getElementById('startCameraBtn');
        const stopBtn = document.getElementById('stopCameraBtn');
        
        startBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Starting...';
        startBtn.disabled = true;
        
        const response = await fetch('/api/camera/start');
        const data = await response.json();
        
        if (data.success) {
            // Show camera feed
            document.getElementById('cameraContainer').style.display = 'block';
            document.getElementById('cameraPlaceholder').style.display = 'none';
            
            // Update buttons
            startBtn.style.display = 'none';
            stopBtn.style.display = 'inline-block';
            document.getElementById('fullscreenBtn').style.display = 'inline-block';
            
            // Show loading indicator and delay to prevent initial errors
            const videoFeed = document.getElementById('videoFeed');
            const loadingInfo = document.getElementById('cameraLoadingInfo');
            
            videoFeed.style.opacity = '0.5';
            videoFeed.alt = 'Loading camera feed...';
            loadingInfo.style.display = 'block';
            
            // Wait 3 seconds for camera/AI initialization before loading feed
            setTimeout(() => {
                videoFeed.src = '/video_feed?' + new Date().getTime();
                videoFeed.style.opacity = '1';
                videoFeed.alt = 'Live Camera Feed';
                loadingInfo.style.display = 'none';
                console.log('✅ Camera feed loaded after initialization delay');
            }, 3000);
            
            console.log('✅ Camera started successfully');
        } else {
            // Show detailed error message
            const errorMsg = data.message.replace(/\n/g, '\n• ');
            alert('❌ Camera Error:\n\n• ' + errorMsg + '\n\nTroubleshooting:\n• Close other camera apps (Zoom, Teams, etc.)\n• Try unplugging and reconnecting camera\n• Restart browser\n• Check Windows camera permissions');
        }
    } catch (error) {
        console.error('Error starting camera:', error);
        alert('Error starting camera. Please check console for details.');
    } finally {
        const startBtn = document.getElementById('startCameraBtn');
        startBtn.innerHTML = '<i class="fas fa-play me-1"></i>Start Camera';
        startBtn.disabled = false;
    }
}

async function stopCamera() {
    try {
        const startBtn = document.getElementById('startCameraBtn');
        const stopBtn = document.getElementById('stopCameraBtn');
        
        const response = await fetch('/api/camera/stop');
        const data = await response.json();
        
        if (data.success) {
            // Hide camera feed and loading indicator
            document.getElementById('cameraContainer').style.display = 'none';
            document.getElementById('cameraPlaceholder').style.display = 'block';
            document.getElementById('cameraLoadingInfo').style.display = 'none';
            
            // Update buttons
            startBtn.style.display = 'inline-block';
            stopBtn.style.display = 'none';
            document.getElementById('fullscreenBtn').style.display = 'none';
            
            console.log('✅ Camera stopped successfully');
        }
    } catch (error) {
        console.error('Error stopping camera:', error);
    }
}

async function checkCameraStatus() {
    try {
        const response = await fetch('/api/camera/status');
        const data = await response.json();
        
        const startBtn = document.getElementById('startCameraBtn');
        const stopBtn = document.getElementById('stopCameraBtn');
        
        if (data.active) {
            // Camera is active
            document.getElementById('cameraContainer').style.display = 'block';
            document.getElementById('cameraPlaceholder').style.display = 'none';
            startBtn.style.display = 'none';
            stopBtn.style.display = 'inline-block';
            document.getElementById('fullscreenBtn').style.display = 'inline-block';
            
            // Delay video feed loading to prevent initial error
            setTimeout(() => {
                const videoFeed = document.getElementById('videoFeed');
                videoFeed.src = '/video_feed?' + new Date().getTime();
            }, 1000);
        } else {
            // Camera is inactive - show placeholder by default
            document.getElementById('cameraContainer').style.display = 'none';
            document.getElementById('cameraPlaceholder').style.display = 'block';
            startBtn.style.display = 'inline-block';
            stopBtn.style.display = 'none';
            document.getElementById('fullscreenBtn').style.display = 'none';
        }
    } catch (error) {
        console.error('Error checking camera status:', error);
        // Default to inactive state on error
        document.getElementById('cameraContainer').style.display = 'none';
        document.getElementById('cameraPlaceholder').style.display = 'block';
    }
}

function toggleFullscreen() {
    const videoFeed = document.getElementById('videoFeed');
    
    if (!document.fullscreenElement) {
        // Enter fullscreen
        if (videoFeed.requestFullscreen) {
            videoFeed.requestFullscreen();
        } else if (videoFeed.webkitRequestFullscreen) {
            videoFeed.webkitRequestFullscreen();
        } else if (videoFeed.msRequestFullscreen) {
            videoFeed.msRequestFullscreen();
        }
        
        // Update button
        document.getElementById('fullscreenBtn').innerHTML = '<i class="fas fa-compress me-1"></i>Exit Fullscreen';
    } else {
        // Exit fullscreen
        if (document.exitFullscreen) {
            document.exitFullscreen();
        } else if (document.webkitExitFullscreen) {
            document.webkitExitFullscreen();
        } else if (document.msExitFullscreen) {
            document.msExitFullscreen();
        }
        
        // Update button
        document.getElementById('fullscreenBtn').innerHTML = '<i class="fas fa-expand me-1"></i>Fullscreen';
    }
}

// Listen for fullscreen changes
document.addEventListener('fullscreenchange', function() {
    const fullscreenBtn = document.getElementById('fullscreenBtn');
    if (document.fullscreenElement) {
        fullscreenBtn.innerHTML = '<i class="fas fa-compress me-1"></i>Exit Fullscreen';
    } else {
        fullscreenBtn.innerHTML = '<i class="fas fa-expand me-1"></i>Fullscreen';
    }
});

/**
 * Export functions for global access
 */
window.refreshAttendance = refreshAttendance;
window.viewStudentImages = viewStudentImages;
window.showImageModal = showImageModal;
window.startCamera = startCamera;
window.stopCamera = stopCamera;
window.toggleFullscreen = toggleFullscreen;
