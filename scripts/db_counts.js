// In so don / so don da huy / so user bi khoa trong DB EShop (doi chieu voi so checkout thanh cong trong .jtl).
const { DatabaseSync } = require('node:sqlite');
const d = new DatabaseSync(require('path').resolve(__dirname, '../../eshop-sut/backend/database.sqlite'));
const one = (q) => d.prepare(q).get().c;
console.log(`orders=${one('select count(*) c from orders')} canceled=${one("select count(*) c from orders where status='canceled'")} locked=${one('select count(*) c from users where locked_until is not null')}`);
