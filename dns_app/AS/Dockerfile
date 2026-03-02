FROM python:3.10-slim
WORKDIR /app
COPY app.py /app/app.py
COPY records.txt /app/records.txt
EXPOSE 53533/udp
CMD ["python", "app.py"]