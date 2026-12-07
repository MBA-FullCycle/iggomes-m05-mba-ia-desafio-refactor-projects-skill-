function createCourseModel(db) {
    return {
        findActiveById: (id) => db.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]),
        findAll: () => db.all('SELECT id, title FROM courses ORDER BY id'),
    };
}

module.exports = { createCourseModel };
