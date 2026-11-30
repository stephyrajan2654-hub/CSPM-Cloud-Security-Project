import customtkinter as ctk
import tkinter as tk
import boto3
import time
import threading
import os
from PIL import Image

# Set the appearance mode and color theme for a professional look
ctk.set_appearance_mode("Dark")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class CSPMApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cloud Security Posture Management Tool")
        self.geometry("900x650")
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Variables to store AWS credentials
        self.aws_access_key = ""
        self.aws_secret_key = ""
        self.aws_region = "us-east-1"
        
        # Store scan results
        self.scan_results = ""

        # Setup container for frames
        self.container = ctk.CTkFrame(self)
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        
        # Initialize all pages
        for F in (SplashPage, CredentialsPage, ScanPage, ReportPage):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        # Show the first page (Splash screen with Logo)
        self.show_frame(SplashPage)

    def show_frame(self, cont):
        frame = self.frames[cont]
        frame.tkraise()
        # If switching to scan page, prepare it
        if cont == ScanPage:
            frame.prepare_scan()
        # If switching to report page, display the findings
        if cont == ReportPage:
            frame.display_report()

class SplashPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Try to load the logo image
        logo_path = os.path.join(os.path.dirname(__file__), "logo.png")
        if os.path.exists(logo_path):
            try:
                logo_img = ctk.CTkImage(light_image=Image.open(logo_path),
                                        dark_image=Image.open(logo_path),
                                        size=(220, 220))
                logo_lbl = ctk.CTkLabel(self, image=logo_img, text="")
                logo_lbl.pack(pady=(80, 20))
            except Exception as e:
                print("Failed to load logo:", e)
        else:
            # Fallback if image is missing
            ctk.CTkLabel(self, text="☁️🛡️", font=ctk.CTkFont(size=80)).pack(pady=(80, 20))
        
        # Page Title & Styling
        title_lbl = ctk.CTkLabel(self, text="Cloud Security Posture Management Tool", font=ctk.CTkFont(size=36, weight="bold", family="Helvetica"))
        title_lbl.pack(pady=10)
        
        sub_lbl = ctk.CTkLabel(self, text="Professional Real-Time AWS Security & Compliance Scanner", font=ctk.CTkFont(size=18), text_color="gray")
        sub_lbl.pack(pady=(0, 50))

        # Get Started Button
        start_btn = ctk.CTkButton(
            self, 
            text="Get Started  →", 
            font=ctk.CTkFont(size=18, weight="bold"), 
            height=50, 
            width=250, 
            corner_radius=8,
            command=lambda: self.controller.show_frame(CredentialsPage)
        )
        start_btn.pack(pady=20)

class CredentialsPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Page Title & Styling
        title_lbl = ctk.CTkLabel(self, text="AWS Credentials Setup", font=ctk.CTkFont(size=28, weight="bold", family="Helvetica"))
        title_lbl.pack(pady=(80, 10))
        
        sub_lbl = ctk.CTkLabel(self, text="Please enter your AWS keys to securely connect and run the scan.", font=ctk.CTkFont(size=14), text_color="gray")
        sub_lbl.pack(pady=(0, 40))

        # Credentials Form Container
        form_frame = ctk.CTkFrame(self, fg_color="#2b2b2b", corner_radius=15)
        form_frame.pack(pady=10, padx=20, ipadx=20, ipady=20)

        ctk.CTkLabel(form_frame, text="AWS Access Key:", font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=15, pady=15, sticky="e")
        self.access_key_entry = ctk.CTkEntry(form_frame, width=350, show="*")
        self.access_key_entry.grid(row=0, column=1, padx=15, pady=15)

        ctk.CTkLabel(form_frame, text="AWS Secret Key:", font=ctk.CTkFont(size=14)).grid(row=1, column=0, padx=15, pady=15, sticky="e")
        self.secret_key_entry = ctk.CTkEntry(form_frame, width=350, show="*")
        self.secret_key_entry.grid(row=1, column=1, padx=15, pady=15)

        ctk.CTkLabel(form_frame, text="AWS Region:", font=ctk.CTkFont(size=14)).grid(row=2, column=0, padx=15, pady=15, sticky="e")
        self.region_entry = ctk.CTkEntry(form_frame, width=350)
        self.region_entry.insert(0, "us-east-1")
        self.region_entry.grid(row=2, column=1, padx=15, pady=15)

        # Error label
        self.error_lbl = ctk.CTkLabel(self, text="", text_color="#ff4d4d", font=ctk.CTkFont(weight="bold"))
        self.error_lbl.pack(pady=15)

        # Next Button
        next_btn = ctk.CTkButton(
            self, 
            text="Connect & Proceed", 
            font=ctk.CTkFont(size=16, weight="bold"), 
            height=45, 
            width=220, 
            corner_radius=8,
            command=self.go_next
        )
        next_btn.pack(pady=10)

        # Back to Splash Button
        back_btn = ctk.CTkButton(
            self, 
            text="← Back", 
            font=ctk.CTkFont(size=14), 
            height=35, 
            width=100, 
            fg_color="transparent",
            hover_color="#333333",
            command=lambda: self.controller.show_frame(SplashPage)
        )
        back_btn.pack(pady=5)

    def go_next(self):
        ak = self.access_key_entry.get().strip()
        sk = self.secret_key_entry.get().strip()
        region = self.region_entry.get().strip()

        if not ak or not sk:
            self.error_lbl.configure(text="Error: Please enter both Access Key and Secret Key.")
            return

        # Clear error and move to next page
        self.error_lbl.configure(text="")
        self.controller.aws_access_key = ak
        self.controller.aws_secret_key = sk
        self.controller.aws_region = region
        self.controller.show_frame(ScanPage)

class ScanPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        title_lbl = ctk.CTkLabel(self, text="Real-Time Security Scanner", font=ctk.CTkFont(size=26, weight="bold"))
        title_lbl.pack(pady=(40, 20))

        self.progress = ctk.CTkProgressBar(self, width=700, height=15)
        self.progress.pack(pady=10)
        self.progress.set(0)

        # Terminal style log output
        self.log_box = ctk.CTkTextbox(self, width=750, height=350, font=ctk.CTkFont(family="Consolas", size=14), fg_color="#1e1e1e", text_color="#00ff00")
        self.log_box.pack(pady=20)

        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=10)

        self.start_btn = ctk.CTkButton(self.btn_frame, text="Start Security Scan", font=ctk.CTkFont(weight="bold"), command=self.run_scan, width=180, height=40)
        self.start_btn.grid(row=0, column=0, padx=15)

        self.next_btn = ctk.CTkButton(self.btn_frame, text="View Final Report ->", font=ctk.CTkFont(weight="bold"), state="disabled", command=lambda: self.controller.show_frame(ReportPage), width=180, height=40, fg_color="#28a745", hover_color="#218838")
        self.next_btn.grid(row=0, column=1, padx=15)

    def prepare_scan(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.log_box.insert(tk.END, "> System Ready. Waiting to start scan...\n")
        self.log_box.configure(state="disabled")
        self.progress.set(0)
        self.next_btn.configure(state="disabled")
        self.start_btn.configure(state="normal")

    def log(self, text):
        self.log_box.configure(state="normal")
        self.log_box.insert(tk.END, text + "\n")
        self.log_box.see(tk.END)
        self.log_box.configure(state="disabled")

    def run_scan(self):
        self.start_btn.configure(state="disabled")
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", tk.END)
        self.log_box.configure(state="disabled")
        self.log("> Initializing AWS Security Scan...")
        self.progress.set(0.05)
        
        # Run in thread to not block UI
        threading.Thread(target=self._scan_thread, daemon=True).start()

    def _scan_thread(self):
        try:
            session = boto3.Session(
                aws_access_key_id=self.controller.aws_access_key,
                aws_secret_access_key=self.controller.aws_secret_key,
                region_name=self.controller.aws_region
            )

            results = []
            results.append("=====================================================")
            results.append("             AWS COMPLIANCE & SECURITY REPORT        ")
            results.append("=====================================================")

            # S3 Scan
            self.log("> [1/2] Connecting to S3...")
            time.sleep(1) # Artificial delay for visual effect
            s3 = session.client('s3')
            self.progress.set(0.2)
            
            buckets = s3.list_buckets()
            self.log(f"> Found {len(buckets.get('Buckets', []))} S3 buckets.")
            
            results.append("\n[ S3 BUCKET COMPLIANCE ]")
            if not buckets.get('Buckets'):
                results.append("No S3 buckets found in this account.")
            
            bucket_count = len(buckets.get('Buckets', []))
            for i, bucket in enumerate(buckets.get('Buckets', [])):
                b_name = bucket['Name']
                self.log(f"> Analyzing Bucket: {b_name}...")
                results.append(f"\nBucket: {b_name}")
                
                # Check Public Access Block
                try:
                    pab = s3.get_public_access_block(Bucket=b_name)
                    conf = pab.get('PublicAccessBlockConfiguration', {})
                    if conf.get('BlockPublicAcls') and conf.get('BlockPublicPolicy'):
                        results.append("  [✅ SAFE] Public Access is Blocked. (CIS Benchmark 2.1.5, PCI-DSS)")
                    else:
                        results.append("  [⚠️ WARNING] Public Access Block is PARTIALLY ENABLED. (CIS Benchmark 2.1.5, PCI-DSS)")
                except Exception as e:
                    if 'NoSuchPublicAccessBlockConfiguration' in str(e):
                        results.append("  [❌ CRITICAL] Public Access Block is NOT CONFIGURED (Potentially Public - CIS 2.1.5).")
                    else:
                        results.append(f"  [⚠️ ERROR] Could not read Public Access Block: Access Denied or Missing Permission")

                # Check Encryption
                try:
                    enc = s3.get_bucket_encryption(Bucket=b_name)
                    rules = enc.get('ServerSideEncryptionConfiguration', {}).get('Rules', [])
                    if rules:
                        results.append("  [✅ SAFE] Default Server-Side Encryption is ENABLED. (CIS Benchmark 2.1.1, HIPAA, GDPR)")
                except Exception as e:
                    if 'ServerSideEncryptionConfigurationNotFoundError' in str(e):
                        results.append("  [❌ CRITICAL] Server-Side Encryption is DISABLED. (CIS Benchmark 2.1.1, HIPAA, GDPR)")
                    else:
                        results.append(f"  [⚠️ ERROR] Could not read Encryption: Access Denied")

                # Check Versioning
                try:
                    ver = s3.get_bucket_versioning(Bucket=b_name)
                    status = ver.get('Status')
                    if status == 'Enabled':
                        results.append("  [✅ SAFE] Object Versioning is ENABLED. (NIST CSF, Ransomware Protection)")
                    else:
                        results.append("  [⚠️ WARNING] Object Versioning is DISABLED (NIST CSF, Ransomware risk).")
                except Exception as e:
                    results.append(f"  [⚠️ ERROR] Could not read Versioning: Access Denied")
                    
                self.progress.set(0.2 + (0.4 * ((i + 1) / bucket_count)))

            self.progress.set(0.6)
            
            # EC2 Scan
            self.log("> [2/2] Connecting to EC2 to check Security Groups...")
            time.sleep(1)
            ec2 = session.client('ec2')
            sg_response = ec2.describe_security_groups()
            
            results.append("\n[ EC2 SECURITY GROUPS COMPLIANCE ]")
            sgs = sg_response.get('SecurityGroups', [])
            self.log(f"> Found {len(sgs)} Security Groups.")
            self.progress.set(0.8)
            time.sleep(0.5)
            
            found_sg_issue = False
            for sg in sgs:
                for perm in sg.get('IpPermissions', []):
                    for ip in perm.get('IpRanges', []):
                        if ip.get('CidrIp') == '0.0.0.0/0':
                            port = perm.get('FromPort', 'All')
                            to_port = perm.get('ToPort', 'All')
                            results.append(f"  [❌ CRITICAL] Port {port}-{to_port} is open to the public (0.0.0.0/0) in SG: {sg.get('GroupName')} (CIS 4.1/4.2)")
                            found_sg_issue = True
            
            if not found_sg_issue:
                results.append("  [✅ SAFE] No overly permissive rules (0.0.0.0/0) found in Security Groups. (CIS 4.1/4.2)")

            self.progress.set(1.0)
            self.log("\n> Scan Complete! You can now view the final report.")
            
            self.controller.scan_results = "\n".join(results)
            self.next_btn.configure(state="normal")

        except Exception as e:
            self.log(f"\n> [ERROR] An error occurred during scan:\n{str(e)}")
            self.log("> Please check your AWS Credentials and Region.")
            self.controller.scan_results = f"Scan Failed.\nError Details:\n{str(e)}\n\nPlease ensure your keys are correct and have appropriate permissions."
            self.progress.set(1.0)
            self.next_btn.configure(state="normal")


class ReportPage(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        title_lbl = ctk.CTkLabel(self, text="Compliance Report & Security Guide", font=ctk.CTkFont(size=26, weight="bold"))
        title_lbl.pack(pady=(20, 10))

        # Tabs for Report vs Guide
        self.tabview = ctk.CTkTabview(self, width=800, height=450)
        self.tabview.pack(pady=10, padx=20, fill="both", expand=True)
        
        self.tabview.add("Compliance Report")
        self.tabview.add("Future Security Guide")

        # Report Tab
        self.report_box = ctk.CTkTextbox(self.tabview.tab("Compliance Report"), font=ctk.CTkFont(family="Consolas", size=14))
        self.report_box.pack(fill="both", expand=True, padx=10, pady=10)

        # Guide Tab
        self.guide_box = ctk.CTkTextbox(self.tabview.tab("Future Security Guide"), font=ctk.CTkFont(size=14))
        self.guide_box.pack(fill="both", expand=True, padx=10, pady=10)
        self.populate_guide()

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=15)

        ctk.CTkButton(btn_frame, text="Save Report to File", font=ctk.CTkFont(weight="bold"), command=self.save_report, width=180, height=40).grid(row=0, column=0, padx=15)
        ctk.CTkButton(btn_frame, text="Restart App", font=ctk.CTkFont(weight="bold"), command=lambda: self.controller.show_frame(SplashPage), fg_color="#5a6268", hover_color="#343a40", width=180, height=40).grid(row=0, column=1, padx=15)

    def display_report(self):
        self.report_box.configure(state="normal")
        self.report_box.delete("1.0", tk.END)
        self.report_box.tag_config("center", justify="center")
        self.report_box.insert(tk.END, self.controller.scan_results, "center")
        self.report_box.configure(state="disabled")

    def populate_guide(self):
        guide_text = """
🛡️ FUTURE AWS SECURITY PROTECTION GUIDE

1. IDENTITY & ACCESS MANAGEMENT (IAM)
   • Enable MFA (Multi-Factor Authentication) for the Root user and all IAM users.
   • Use IAM Roles for EC2 instances and applications instead of hardcoding Access Keys.
   • Follow the Principle of Least Privilege (PoLP): Grant only the permissions required.
   • Rotate access keys regularly (every 90 days).

2. AMAZON S3 SECURITY
   • Enable "Block Public Access" at the account level if public buckets are not needed.
   • Turn on S3 Versioning to protect against accidental overwrites and ransomware.
   • Enable Server-Side Encryption (SSE-S3 or SSE-KMS) by default for all buckets.
   • Use Bucket Policies to restrict access to specific IP addresses or VPC endpoints.

3. NETWORK SECURITY (VPC & EC2)
   • Never use 0.0.0.0/0 for SSH (Port 22) or RDP (Port 3389) in Security Groups.
   • Use AWS Systems Manager (SSM) Session Manager instead of opening SSH ports.
   • Place databases in Private Subnets with no direct internet route.

4. MONITORING & THREAT DETECTION
   • Enable AWS CloudTrail in all regions to log all API activities.
   • Enable Amazon GuardDuty for intelligent threat detection.
   • Set up AWS Security Hub and AWS Config to monitor compliance continuously.
   • Set up billing alerts to notify you of unexpected resource usage.

Remember: Cloud security is a shared responsibility. AWS secures the physical infrastructure, but YOU are responsible for securing the data and configurations inside AWS.
"""
        self.guide_box.insert("1.0", guide_text)
        self.guide_box.configure(state="disabled")

    def save_report(self):
        try:
            with open("aws_compliance_report.txt", "w", encoding="utf-8") as f:
                f.write(self.controller.scan_results)
                f.write("\n\n" + self.guide_box.get("1.0", tk.END))
            
            # Simple popup
            popup = ctk.CTkToplevel(self)
            popup.title("Success")
            popup.geometry("350x150")
            popup.transient(self.winfo_toplevel())
            popup.grab_set()
            ctk.CTkLabel(popup, text="Report successfully saved to:\naws_compliance_report.txt", font=ctk.CTkFont(size=14), pady=30).pack()
            ctk.CTkButton(popup, text="OK", command=popup.destroy, width=100).pack()
        except Exception as e:
            popup = ctk.CTkToplevel(self)
            popup.title("Error")
            popup.geometry("350x150")
            ctk.CTkLabel(popup, text=f"Failed to save report:\n{str(e)}", text_color="red", pady=30).pack()
            ctk.CTkButton(popup, text="OK", command=popup.destroy, width=100).pack()

if __name__ == "__main__":
    app = CSPMApp()
    app.mainloop()
