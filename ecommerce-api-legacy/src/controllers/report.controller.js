const { PAYMENT_STATUS } = require('../models/payment.model');

const UNKNOWN_STUDENT = 'Unknown';

function createReportController({ courseModel }) {
    return {
        async getFinancialReport() {
            const rows = await courseModel.listWithEnrollmentsAndPayments();

            const coursesById = new Map();
            for (const row of rows) {
                if (!coursesById.has(row.course_id)) {
                    coursesById.set(row.course_id, { title: row.course_title, revenue: 0, students: [] });
                }
                if (row.enrollment_id === null) continue;

                const course = coursesById.get(row.course_id);
                const hasPayment = row.payment_id !== null;
                if (hasPayment && row.payment_status === PAYMENT_STATUS.PAID) {
                    course.revenue += row.payment_amount;
                }
                course.students.push({
                    name: row.user_id === null ? UNKNOWN_STUDENT : row.user_name,
                    amountPaid: hasPayment ? row.payment_amount : 0,
                });
            }

            // Mantém a ordem da versão original: cursos sem matrícula primeiro e depois os demais,
            // cada grupo por id (era a ordem em que os callbacks de cada curso terminavam).
            const courses = [...coursesById.values()];
            return [
                ...courses.filter((course) => course.students.length === 0),
                ...courses.filter((course) => course.students.length > 0),
            ];
        },
    };
}

module.exports = { createReportController };
