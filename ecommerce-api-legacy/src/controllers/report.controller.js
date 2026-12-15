const { PAYMENT_STATUS } = require('../models/payment.model');

const UNKNOWN_STUDENT = 'Unknown';

function createReportController({ courseModel, enrollmentModel }) {
    return {
        async financialReport() {
            const [courses, rows] = await Promise.all([
                courseModel.findAll(),
                enrollmentModel.findAllWithStudentAndPayment(),
            ]);

            const byCourse = new Map(courses.map((c) => [c.id, { course: c.title, revenue: 0, students: [] }]));
            for (const row of rows) {
                const entry = byCourse.get(row.course_id);
                if (!entry) continue;
                if (row.payment_status === PAYMENT_STATUS.PAID) entry.revenue += row.payment_amount;
                entry.students.push({
                    student: row.student_name || UNKNOWN_STUDENT,
                    paid: row.payment_amount || 0,
                });
            }

            // Mesma ordem que a versão anterior produzia: cursos sem matrícula primeiro, depois por id.
            const entries = courses.map((c) => byCourse.get(c.id));
            return [
                ...entries.filter((e) => e.students.length === 0),
                ...entries.filter((e) => e.students.length > 0),
            ];
        },
    };
}

module.exports = { createReportController };
