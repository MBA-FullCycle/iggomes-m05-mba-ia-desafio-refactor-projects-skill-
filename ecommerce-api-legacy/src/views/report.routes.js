const express = require('express');
const { asyncHandler } = require('../errors');

function createReportRoutes(reportController) {
    const router = express.Router();

    router.get('/api/admin/financial-report', asyncHandler(async (req, res) => {
        const courses = await reportController.getFinancialReport();
        res.json(courses.map((course) => ({
            course: course.title,
            revenue: course.revenue,
            students: course.students.map((student) => ({ student: student.name, paid: student.amountPaid })),
        })));
    }));

    return router;
}

module.exports = { createReportRoutes };
