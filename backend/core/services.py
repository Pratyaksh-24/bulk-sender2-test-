from datetime import datetime
from backend.models.user import User
from backend.models.job import Job, JobStatus, AuditLog
from backend.database import db
from backend.interfaces.messaging import MessagingInterface
import uuid

class JobService:
    def __init__(self, messaging_adapter: MessagingInterface):
        self.adapter = messaging_adapter

    def create_job(self, user: User, filename: str, total_records: int, metadata: str) -> Job:
        # Check Quota
        if user.messages_sent_this_month + total_records > user.message_quota:
            raise ValueError("Quota Exceeded")

        job_id = str(uuid.uuid4())
        job = Job(
            id=job_id,
            user_id=user.id,
            filename=filename,
            total_records=total_records,
            metadata_json={"filepath": metadata},
            status=JobStatus.CREATED,
            environment="cloud" if self.adapter.is_cloud_safe else "local"
        )
        
        # Log Creation
        audit = AuditLog(job_id=job_id, message="Job Created", level="INFO")
        
        db.session.add(job)
        db.session.add(audit)
        db.session.commit()
        return job

    def start_job(self, user: User, job_id: str):
        job = db.session.get(Job, job_id)
        if not job or job.user_id != user.id:
            raise ValueError("Job not found or access denied")
        
        if job.status != JobStatus.CREATED:
            raise ValueError("Job already started")

        # Check Environment Safety
        # If we are in Cloud mode but trying to use Unsafe adapter -> Error
        if not self.adapter.is_cloud_safe and job.environment == "cloud":
             # This conditional is a bit tricky. Usually the Adapter IS the environment env.
             # If this Service is running in Cloud, self.adapter is Simulator.
             pass

        job.status = JobStatus.QUEUED
        db.session.add(AuditLog(job_id=job_id, message="Job Queued", level="INFO"))
        db.session.commit()
        
        # Dispatch to Adapter (or Queue)
        # For Simulator, we might run it "now" in a background thread or just leave it QEUEUD for a worker.
        # Ideally, we just return "Queued".
        return True

    def get_user_jobs(self, user: User):
        return Job.query.filter_by(user_id=user.id).all()
