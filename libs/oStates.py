__author__ = 'osb holding jsc'

from enum import Enum

from statemachine import StateMachine, transition
from statemachine.states import States
class CR_Status(Enum):
    draft       = 1
    reviewing   = 2
    approved    = 3
    delivering  = 4
    closed      = 5
    archived    = 6
    rejected    = 7
    def arrow(self):
        resp = []
        for i in CR_Status:
            if i.value != self.value:
                resp.append('<i class="fa fa-circle" style="font-size:12px;color:gray"></i>')
            else:
                if i.name == 'rejected':
                    resp.append('<i class="fa fa-circle" style="font-size:12px;color:red"></i>')
                else:
                    resp.append('<i class="fa fa-circle" style="font-size:12px;color:blue"></i>')
        _s = '<span style="font-size:12px;color:blue;">&rarr;</span>'.join(resp)
        return _s

class WorkProcess(StateMachine):
    states = States.from_enum(
        CR_Status, initial=CR_Status.draft, final=[CR_Status.archived, CR_Status.rejected]
    )
    save    = states.draft.to(states.draft) | states.reviewing.to(states.reviewing)|states.approved.to(states.approved)|states.delivering.to(states.delivering)
    review = states.draft.to(states.reviewing)
    approve = states.reviewing.to(states.approved)
    deliver = states.approved.to(states.delivering)
    close   = states.delivering.to(states.closed)|states.approved.to(states.closed)
    archive = states.closed.to(states.archived)
    reject  = states.reviewing.to(states.rejected) | states.draft.to(states.rejected)
    def canLock(self):
        x = self.canGo()
        if 'deliver' in x or 'close' in x:
            return True
        else:
            return False
        pass
    def canGo(self):
        resp = []
        for allowed_event in self.allowed_events:
            resp.append(allowed_event.name)
        return resp
    def Go(self, transaction_name = ''):
        try:
            for allowed_event in self.allowed_events:
                if allowed_event.name == transaction_name:
                    allowed_event()
                    return True
            return False
        except:
            return False
    def test(self):

        pass

class DOC_Status(Enum):
    draft = 1
    publishing = 2
    closed = 3
    archived = 4
    def arrow(self):
        resp = []
        for i in DOC_Status:
            if i.value != self.value:
                resp.append('<i class="fa fa-circle" style="font-size:12px;color:gray"></i>')
            else:
                resp.append('<i class="fa fa-circle" style="font-size:12px;color:red"></i>')
        _s = '<span style="font-size:12px;color:blue;">&rarr;</span>'.join(resp)
        return _s

class DocWorkProcess(StateMachine):
    states = States.from_enum(
        DOC_Status, initial=DOC_Status.draft, final=DOC_Status.archived
    )
    save    = states.draft.to(states.draft) | states.publishing.to(states.publishing)
    publish = states.draft.to(states.publishing)
    close = states.publishing.to(states.closed)
    archive = states.closed.to(states.archived)
    def canGo(self):
        resp = []
        for allowed_event in self.allowed_events:
            resp.append(allowed_event.name)
        return resp
    def Go(self, transaction_name = ''):
        try:
            for allowed_event in self.allowed_events:
                if allowed_event.name == transaction_name:
                    allowed_event()
                    return True
            return False
        except:
            return False
    def test(self):

        pass
# end
