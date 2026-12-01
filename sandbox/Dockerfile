# סביבת sandbox מינימלית, חד-פעמית, ללא רשת, לבדיקת תקינות פקודות.
# בנייה: docker build -t nl2cli-sandbox -f sandbox/Dockerfile sandbox/
FROM alpine:3.20

# כלים בסיסיים כדי שיהיה אפשר לבדוק פקודות "מסוג ipconfig/dir/tasklist"
# בגרסאות ה-Linux המקבילות (ip, ls, ps), למי שרוצה לוודא לוגיקה דומה.
RUN apk add --no-cache coreutils findutils procps iproute2 grep

WORKDIR /sandbox

# משתמש לא-root כשכבת הגנה נוספת
RUN adduser -D runner
USER runner

CMD ["sh"]
