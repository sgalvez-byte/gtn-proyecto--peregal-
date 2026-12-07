// Se ejecuta al arrancar Jenkins: crea el usuario admin y el job del pipeline (solo la primera vez).
import jenkins.model.Jenkins
import hudson.security.HudsonPrivateSecurityRealm
import hudson.security.FullControlOnceLoggedInAuthorizationStrategy
import hudson.plugins.git.GitSCM
import hudson.plugins.git.BranchSpec
import org.jenkinsci.plugins.workflow.job.WorkflowJob
import org.jenkinsci.plugins.workflow.cps.CpsScmFlowDefinition

def j = Jenkins.get()

if (!(j.getSecurityRealm() instanceof HudsonPrivateSecurityRealm)) {
  def usuario = System.getenv('JENKINS_ADMIN_USER') ?: 'admin'
  def clave = System.getenv('JENKINS_ADMIN_PASSWORD') ?: 'peregal-2026'
  def realm = new HudsonPrivateSecurityRealm(false)
  realm.createAccount(usuario, clave)
  j.setSecurityRealm(realm)
  def estrategia = new FullControlOnceLoggedInAuthorizationStrategy()
  estrategia.setAllowAnonymousRead(false)
  j.setAuthorizationStrategy(estrategia)
}

def nombreJob = 'gtn-proyecto-peregal'
if (j.getItem(nombreJob) == null) {
  def scm = new GitSCM(
    GitSCM.createRepoList('https://github.com/sgalvez-byte/gtn-proyecto--peregal-.git', null),
    [new BranchSpec('*/main')], null, null, [])
  def job = j.createProject(WorkflowJob, nombreJob)
  job.setDescription('Pipeline del Portafolio académico (caso 01): valida IaC, genera el sitio, despliega el stack y publica en S3.')
  job.setDefinition(new CpsScmFlowDefinition(scm, 'Jenkinsfile'))
  job.save()
}

j.save()
