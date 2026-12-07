function createEnrollmentModel(db) {
    return {
        create: async (userId, courseId) => {
            const { lastID } = await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
            return lastID;
        },
        deleteByUserId: (userId) => db.run('DELETE FROM enrollments WHERE user_id = ?', [userId]),
        // Uma consulta para o relatório inteiro (antes: 1 + C + 2·M consultas).
        // Para cada matrícula, nome do aluno e o primeiro pagamento, como o db.get original.
        findAllWithStudentAndPayment: () => db.all(
            `SELECT e.id AS enrollment_id, e.course_id, u.name AS student_name,
                    p.amount AS payment_amount, p.status AS payment_status
               FROM enrollments e
               LEFT JOIN users u ON u.id = e.user_id
               LEFT JOIN payments p ON p.id = (
                    SELECT MIN(p2.id) FROM payments p2 WHERE p2.enrollment_id = e.id)
              ORDER BY e.course_id, e.id`,
        ),
    };
}

module.exports = { createEnrollmentModel };
