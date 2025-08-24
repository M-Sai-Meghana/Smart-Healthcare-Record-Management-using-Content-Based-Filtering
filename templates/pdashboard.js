document.addEventListener('DOMContentLoaded', () => {
    const personalDetailsBtn = document.getElementById('personalDetailsBtn');
    const medicalRecordsBtn = document.getElementById('medicalRecordsBtn');
    const appointmentsBtn = document.getElementById('appointmentsBtn');
    const bookAppointmentBtn = document.getElementById('bookAppointmentBtn');
    const searchDoctorBtn = document.getElementById('searchDoctorBtn'); // New

    const personalDetailsSection = document.getElementById('personalDetails');
    const medicalRecordsSection = document.getElementById('medicalRecords');
    const appointmentsSection = document.getElementById('appointments');
    const bookAppointmentSection = document.getElementById('bookAppointment');
    const searchDoctorSection = document.getElementById('searchDoctor'); // New

    const appointmentForm = document.getElementById('appointmentForm');
    const searchDoctorForm = document.getElementById('searchDoctorForm'); // New
    const searchResults = document.getElementById('searchResults'); // New

    // Switch between sections
    personalDetailsBtn.addEventListener('click', () => showSection(personalDetailsSection));
    medicalRecordsBtn.addEventListener('click', () => showSection(medicalRecordsSection));
    appointmentsBtn.addEventListener('click', () => showSection(appointmentsSection));
    bookAppointmentBtn.addEventListener('click', () => showSection(bookAppointmentSection));
    searchDoctorBtn.addEventListener('click', () => showSection(searchDoctorSection)); // New

    function showSection(section) {
        // Hide all sections
        const sections = document.querySelectorAll('.dashboard-section');
        sections.forEach((sec) => {
            sec.classList.remove('active');
        });

        // Show selected section
        section.classList.add('active');
    }

    // Book appointment functionality
    appointmentForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const doctorName = document.getElementById('doctorName').value;
        const appointmentDate = document.getElementById('appointmentDate').value;
        const appointmentTime = document.getElementById('appointmentTime').value;

        alert(`Appointment booked successfully!\nDoctor: ${doctorName}\nDate: ${appointmentDate}\nTime: ${appointmentTime}`);

        // Optionally reset the form
        appointmentForm.reset();
    });

    // Search doctor functionality
    searchDoctorForm.addEventListener('submit', (e) => {
        e.preventDefault();

        const disease = document.getElementById('disease').value.trim().toLowerCase();

        // Example database of doctors and specialties
        const doctors = [
            { name: 'Dr. Smith', specialty: 'Diabetes' },
            { name: 'Dr. Lee', specialty: 'Cardiology' },
            { name: 'Dr. Taylor', specialty: 'Hypertension' },
            { name: 'Dr. Patel', specialty: 'Orthopedics' }
        ];

        // Clear previous results
        searchResults.innerHTML = '';

        // Filter doctors based on the disease
        const filteredDoctors = doctors.filter(doctor =>
            doctor.specialty.toLowerCase().includes(disease)
        );

        // Display results or show alert if no matches are found
        if (filteredDoctors.length > 0) {
            filteredDoctors.forEach(doctor => {
                const doctorElement = document.createElement('p');
                doctorElement.textContent = `${doctor.name} - ${doctor.specialty}`;
                searchResults.appendChild(doctorElement);
            });
        } else {
            alert('No doctors found for the entered disease. Please try again.');
        }

        // Optionally reset the form
        searchDoctorForm.reset();
    });

    // Show the Personal Details section by default
    showSection(personalDetailsSection);
});
