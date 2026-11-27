function createCourseModel(db) {
    return {
        findActiveById(id) {
            return db.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]);
        },

        // Uma única consulta para o relatório financeiro (antes: 1 + C + 2·M consultas).
        // O pagamento considerado é o primeiro de cada matrícula, como no db.get original.
        listWithEnrollmentsAndPayments() {
            return db.all(
                `SELECT c.id      AS course_id,
                        c.title   AS course_title,
                        e.id      AS enrollment_id,
                        u.id      AS user_id,
                        u.name    AS user_name,
                        p.id      AS payment_id,
                        p.amount  AS payment_amount,
                        p.status  AS payment_status
                   FROM courses c
                   LEFT JOIN enrollments e ON e.course_id = c.id
                   LEFT JOIN users u ON u.id = e.user_id
                   LEFT JOIN (SELECT enrollment_id, MIN(id) AS id FROM payments GROUP BY enrollment_id) first_payment
                          ON first_payment.enrollment_id = e.id
                   LEFT JOIN payments p ON p.id = first_payment.id
                  ORDER BY c.id, e.id`,
            );
        },
    };
}

module.exports = { createCourseModel };
