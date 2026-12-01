const sqlite3 = require('sqlite3');
const { hashPassword } = require('./user.model');
const { PAYMENT_STATUS } = require('./payment.model');

// Expõe a conexão do sqlite3 com Promises e transações serializadas.
function wrapConnection(connection) {
    let transactionQueue = Promise.resolve();

    const db = {
        get(sql, params = []) {
            return new Promise((resolve, reject) => {
                connection.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
            });
        },

        all(sql, params = []) {
            return new Promise((resolve, reject) => {
                connection.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
            });
        },

        run(sql, params = []) {
            return new Promise((resolve, reject) => {
                // `function` (e não arrow) para ler this.lastID e this.changes.
                connection.run(sql, params, function onRun(err) {
                    if (err) return reject(err);
                    return resolve({ lastID: this.lastID, changes: this.changes });
                });
            });
        },

        // Todas as gravações de um caso de uso acontecem numa transação.
        // A fila impede que duas transações se intercalem na mesma conexão.
        transaction(work) {
            const execution = transactionQueue.then(async () => {
                await db.run('BEGIN');
                try {
                    const result = await work();
                    await db.run('COMMIT');
                    return result;
                } catch (err) {
                    await db.run('ROLLBACK');
                    throw err;
                }
            });
            transactionQueue = execution.catch(() => {});
            return execution;
        },
    };

    return db;
}

async function createSchema(db) {
    await db.run('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT)');
    await db.run('CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)');
    await db.run('CREATE TABLE enrollments (id INTEGER PRIMARY KEY, user_id INTEGER, course_id INTEGER)');
    await db.run('CREATE TABLE payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER, amount REAL, status TEXT)');
    await db.run('CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)');
}

async function seed(db) {
    await db.run('INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [
        'Leonan',
        'leonan@fullcycle.com.br',
        await hashPassword('123'),
    ]);
    await db.run(
        "INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)",
    );
    await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await db.run('INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, ?)', [PAYMENT_STATUS.PAID]);
}

async function createDatabase(config) {
    const db = wrapConnection(new sqlite3.Database(config.databaseFile));
    await createSchema(db);
    await seed(db);
    return db;
}

module.exports = { createDatabase };
